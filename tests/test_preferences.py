import io
import json
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, "src")
from preferences import Preferences, release_status


class PreferencesTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.directory = temp.name
        self.prefs = Preferences(self.directory)

    def test_saved_links_and_preferences(self):
        self.prefs.profiles["Travel"] = ["Quiet", 0]
        self.prefs.links["test.desktop"] = "Travel"
        self.prefs.pins.add("test.desktop")
        self.prefs.expanded = True
        self.prefs.interval = 8
        self.prefs.save()
        loaded = Preferences(self.directory)
        self.assertEqual(loaded.links["test.desktop"], "Travel")
        self.assertEqual(loaded.profiles["Travel"], ["Quiet", 0])
        self.assertIn("test.desktop", loaded.pins)
        self.assertEqual(loaded.interval, 8)
        self.assertTrue(loaded.expanded)

    def test_remove_profile_unlinks_only_its_apps(self):
        self.prefs.links.update(a="Focus", b="Gaming", c="Focus")
        self.prefs.remove("Focus")
        self.assertEqual(self.prefs.links, {"b": "Gaming"})
        self.prefs.save()
        self.assertNotIn("Focus", Preferences(self.directory).profiles)

    def test_invalid_settings(self):
        self.prefs.save()
        self.prefs.path.write_text(json.dumps({
            "profiles": {"a": ["Quiet", 9], "b": ["Unknown", 1], "c": ["Balanced", True]},
            "links": {"x": "b"}, "interval": -1, "pins": 5}))
        loaded = Preferences(self.directory)
        self.assertFalse(loaded.profiles)
        self.assertFalse(loaded.links)
        self.assertFalse(loaded.pins)
        self.assertIsNone(loaded.interval)

    def test_corrupt_file_preserved(self):
        self.prefs.save()
        self.prefs.path.write_text("{")
        with self.assertRaises(OSError):
            Preferences(self.directory).save()
        self.assertEqual(self.prefs.path.read_text(), "{")

    @patch("preferences.urlopen")
    def test_release_comparison(self, request):
        request.return_value = io.BytesIO(b'{"tag_name":"v0.12.0"}')
        self.assertIn("Update available", release_status())
        request.return_value = io.BytesIO(b'{"tag_name":"0.1.1"}')
        self.assertIn("No newer", release_status())

    @patch("preferences.urlopen", side_effect=TimeoutError)
    def test_offline(self, request):
        self.assertIn("Unable", release_status())
