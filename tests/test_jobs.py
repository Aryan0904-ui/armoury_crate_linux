"""Exercise the worker with a deterministic stand-in for the GTK main loop."""
import sys
import threading
import unittest
from queue import Queue
from unittest.mock import Mock

sys.path.insert(0, "src")
from hardware.jobs import HardwareJobs


class JobTests(unittest.TestCase):
    def setUp(self):
        self.queue = Queue()
        self.report = Mock()
        self.jobs = HardwareJobs(lambda *args: self.queue.put(args), self.report)
        self.addCleanup(self.jobs.close)

    def drain_one(self):
        callback, *args = self.queue.get(timeout=3)
        self.assertFalse(callback(*args))

    def test_worker_and_ui_threads(self):
        main = threading.get_ident()
        observed = []
        self.jobs.submit("status", threading.get_ident,
                         lambda worker: observed.append((worker, threading.get_ident())))
        self.drain_one()
        self.assertNotEqual(observed[0][0], main)
        self.assertEqual(observed[0][1], main)

    def test_latest_slider_value_wins_and_periodic_reads_do_not_pile_up(self):
        values = []
        reads = []
        for value in range(10):
            self.jobs.submit("brightness", lambda v=value: reads.append(v) or v, values.append)
            self.jobs.submit("status", lambda: "ready", values.append, periodic=True)
        for _ in range(3):
            self.drain_one()
        self.assertEqual(reads, [0, 9])
        self.assertEqual(values, ["ready", 9])

    def test_close_drops_pending_writes_and_late_callbacks(self):
        callback, write = Mock(), Mock()
        self.jobs.submit("status", lambda: 1, callback)
        self.jobs.submit("profile", write, callback)
        self.jobs.close()
        self.drain_one()
        self.jobs.submit("profile", write, callback)
        callback.assert_not_called()
        write.assert_not_called()

    def test_failure_does_not_stall_next_task(self):
        callback = Mock()
        self.jobs.submit("failed read", Mock(side_effect=OSError), callback)
        self.jobs.submit("status", lambda: 1, callback)
        with self.assertLogs(level="ERROR"):
            self.drain_one()
        self.drain_one()
        callback.assert_called_once_with(1)
        self.report.assert_called_once()
