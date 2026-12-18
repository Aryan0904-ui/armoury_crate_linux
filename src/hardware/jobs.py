"""Serialize hardware operations and deliver results on the UI loop."""
from concurrent.futures import ThreadPoolExecutor
import logging


class HardwareJobs:
    def __init__(self, dispatch, report):
        self.dispatch = dispatch
        self.report = report
        self.executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix="asus")
        self.pending = {}
        self.active = None
        self.closed = False

    def submit(self, key, read, apply, *, periodic=False):
        """Called on the UI thread. Keep only the newest queued value per key."""
        if self.closed or (periodic and self.busy(key)):
            return
        # Move replacements to the end to preserve ordering across controls.
        self.pending.pop(key, None)
        self.pending[key] = (read, apply)
        self._start()

    def busy(self, key):
        return self.active == key or key in self.pending

    def _start(self):
        if self.closed or self.active is not None or not self.pending:
            return
        self.active = next(iter(self.pending))
        read, apply = self.pending.pop(self.active)
        future = self.executor.submit(read)
        future.add_done_callback(lambda done: self.dispatch(self._finish, done, apply))

    def _finish(self, future, apply):
        key, self.active = self.active, None
        if self.closed:
            return False
        try:
            result = future.result()
            if key not in self.pending:
                apply(result)
        except Exception:
            logging.exception("Hardware task failed: %s", key)
            self.report(f"Could not complete {key}")
        finally:
            self._start()
        return False

    def close(self):
        self.closed = True
        self.pending.clear()
        self.executor.shutdown(wait=False, cancel_futures=True)
