"""Local settings and game-to-scenario links. No commands are stored here."""
import json
import os
from pathlib import Path
import re
import tempfile
from urllib.request import Request, urlopen

from config import PROFILE_IDS

REPOSITORY = "Shinkhal/armoury_crate_linux"
RELEASES = f"https://github.com/{REPOSITORY}/releases"
BUILD = "0.4.2"
INTERVALS = (1, 2, 4, 8, 15)
DEFAULTS = {"Everyday": ["Balanced", 2], "Gaming": ["Performance", 3], "Focus": ["Quiet", 1]}


def valid_profile(value):
    return (isinstance(value, list) and len(value) == 2 and isinstance(value[0], str)
            and value[0] in PROFILE_IDS and type(value[1]) is int and 0 <= value[1] <= 3)


class Preferences:
    def __init__(self, directory):
        self.path = Path(directory) / "armoury-crate" / "preferences.json"
        self.error = None
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                raise ValueError("Expected an object")
        except FileNotFoundError:
            data = {}
        except (ValueError, OSError) as exc:
            self.error = str(exc)
            data = {}
        profiles = data.get("profiles", DEFAULTS)
        self.profiles = {k: list(v) for k, v in profiles.items()
                         if k.strip() and len(k) <= 40 and valid_profile(v)} if isinstance(profiles, dict) else {}
        links = data.get("links", {})
        self.links = {k: v for k, v in links.items() if isinstance(v, str) and v in self.profiles} if isinstance(links, dict) else {}
        pins = data.get("pins", [])
        self.pins = {p for p in pins if isinstance(p, str)} if isinstance(pins, list) else set()
        interval = data.get("interval")
        self.interval = interval if type(interval) is int and interval in INTERVALS else None
        self.expanded = data.get("expanded") is True

    def remove(self, name):
        del self.profiles[name]
        self.links = {app: profile for app, profile in self.links.items() if profile != name}

    def save(self):
        if self.error:
            raise OSError(f"Cannot read {self.path.name}: {self.error}")
        self.path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        data = dict(profiles=self.profiles, links=self.links, pins=sorted(self.pins),
                    interval=self.interval, expanded=self.expanded)
        with tempfile.NamedTemporaryFile(dir=self.path.parent, mode="w", delete=False) as tmp:
            try:
                json.dump(data, tmp)
                tmp.flush()
                os.replace(tmp.name, self.path)
            finally:
                Path(tmp.name).unlink(missing_ok=True)


def release_status():
    request = Request(f"https://api.github.com/repos/{REPOSITORY}/releases/latest",
                      headers={"User-Agent": "Armoury-Crate-Linux"})
    try:
        with urlopen(request, timeout=6) as response:
            tag = json.load(response)["tag_name"].lstrip("v")
        if not re.fullmatch(r"\d+\.\d+\.\d+", tag):
            return "Check the release notes for the latest version."
        newer = tuple(map(int, tag.split("."))) > tuple(map(int, BUILD.split(".")))
        return f"Update available · {tag}" if newer else f"No newer stable release · latest {tag}"
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return "Unable to check GitHub. Try again or open Releases."
