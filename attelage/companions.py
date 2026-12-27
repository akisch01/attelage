"""Finds and checks companions. A companion is a folder with companion.json and sheet.png."""
import os
import re
import struct

from . import paths
from .state import STATES

WIDTH, HEIGHT, FRAMES = 136, 88, 8
SPEED = {"working": 75, "waiting": 190, "done": 105, "error": 200, "idle": 300}  # default milliseconds per frame


class Companion:
    def __init__(self, folder):
        self.name = os.path.basename(os.path.normpath(folder))
        self.sheet = os.path.join(folder, "sheet.png")
        info = paths.read_json(os.path.join(folder, "companion.json"), {})
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,39}", self.name):
            raise ValueError("folder name must be lowercase letters, digits and dashes")
        if not info:
            raise ValueError("companion.json is missing or invalid")
        title = info.get("title")
        self.title = title if isinstance(title, dict) and all(isinstance(v, str) for v in title.values()) else {}
        if not self.title.get("en"):
            raise ValueError('companion.json needs "title": {"en": "..."}')
        speed = info.get("speed", {})
        if not isinstance(speed, dict) or not all(k in STATES and isinstance(v, int) and v >= 20 for k, v in speed.items()):
            raise ValueError('"speed" must map states to milliseconds (20 or more)')
        self.speed = dict(SPEED, **speed)
        self.author, self.license = str(info.get("author", "")), str(info.get("license", ""))
        try:
            with open(self.sheet, "rb") as f:
                head = f.read(26)
        except OSError:
            raise ValueError("sheet.png is missing")
        want = (WIDTH * FRAMES, HEIGHT * len(STATES))
        if head[:8] != b"\x89PNG\r\n\x1a\n" or struct.unpack(">II", head[16:24]) != want:
            raise ValueError("sheet.png must be a PNG of %d x %d pixels" % want)

    def label(self, language):
        return self.title.get(language) or self.title["en"]


def folders():
    for root in (os.path.join(paths.PACKAGE, "companions"), paths.USER_COMPANIONS):
        try:
            names = sorted(os.listdir(root))
        except OSError:
            continue
        for n in names:
            if os.path.isdir(os.path.join(root, n)):
                yield os.path.join(root, n)


def available():
    """name -> Companion. The user's own companions win over built-in ones with the same name."""
    found = {}
    for folder in folders():
        try:
            c = Companion(folder)
        except ValueError:
            continue
        found[c.name] = c
    return found
