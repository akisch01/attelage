"""The companion without its window: listens to the hooks, keeps the state, builds the menu, notifies."""
import json
import os
import queue
import secrets
import socket
import time

from . import agents, badge, companions, notify, paths, versions
from .i18n import _, duration, language, set_language
from .state import STATES, Tracker

TITLES = {"waiting": "{who} needs you", "done": "{who} is done", "error": "{who} hit an error"}
PROBLEMS = {
    "old": "{name} {v} is too old: run attelage update",
    "reconnect": "{name} {v}: connection to refresh, run attelage update",
    "new": "{name} {v} is newer than what Attelage knows: if it stays silent, run attelage update",
}
WORDS = {"working": "Working", "waiting": "Waiting for you", "done": "Done", "error": "Error", "idle": "Idle"}


class Core:
    def __init__(self):
        self.config = paths.load_config()
        set_language(self.config["language"])
        self.tracker = Tracker()
        self.companion = self.pick(self.config["companion"])
        self.state, self.badge = "idle", []
        self.news = queue.Queue()  # what the watcher found: only the window's thread may show it
        self.watcher = versions.Watcher(agents.ALL, lambda *news: self.news.put(news))
        self.demo = (None, 0)
        self.notifier = notify.notify  # replaced by the window on Windows
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.socket.bind(("127.0.0.1", 0))
        self.socket.setblocking(False)
        self.token = secrets.token_hex(8)
        self.changed = False  # the window must reload the companion or its size
        self.corner = False   # the window must go back to its corner

    @staticmethod
    def pick(name):
        found = companions.available()
        return found.get(name) or found.get("donkey") or next(iter(found.values()))

    def open(self):
        """Once the window is visible: this file tells the hooks that the companion is here, and how to reach it."""
        paths.write_atomic(paths.PORT, ("%d %s" % (self.socket.getsockname()[1], self.token)).encode())
        self.watcher.start()

    def close(self):
        try:
            os.remove(paths.PORT)
        except OSError:
            pass

    def save(self, **values):
        self.config.update(values)
        try:
            paths.save_config(self.config)
        except OSError:
            pass

    # ---- messages
    def poll(self):
        """Handles what arrived. Returns False when it is time to quit."""
        for _i in range(200):
            try:
                raw, sender = self.socket.recvfrom(4096)
            except OSError:
                break
            try:
                m = json.loads(raw)
                if m.get("token") != self.token:
                    continue
                if m["e"] == "ping":
                    self.socket.sendto(json.dumps(self.status()).encode()[:60000], sender)
                elif m["e"] == "quit":
                    return False
                elif m["e"] == "demo" and m["state"] in STATES:
                    self.demo = (m["state"], time.monotonic() + 6)
                elif m["e"] == "reload":
                    self.config = paths.load_config()
                    set_language(self.config["language"])
                    self.companion = self.pick(self.config["companion"])
                    self.changed = True
                elif isinstance(m.get("s"), str):
                    news = self.tracker.receive(m, time.monotonic())
                    if news:
                        self.tell(*news)
            except (ValueError, KeyError, TypeError, AttributeError, OSError):
                pass
        while not self.news.empty():
            a, kind, version = self.news.get()
            if self.config["notifications"]:
                self.notifier("Attelage", self.problem(a, kind, version))
        now = time.monotonic()
        playing = now < self.demo[1]
        self.state = self.demo[0] if playing else self.tracker.shown(now)
        self.badge = badge.rectangles(self.tracker.counts(now)) if self.config["counter"] and not playing else []
        return True

    @staticmethod
    def problem(a, kind, version):
        return _(PROBLEMS[kind], name=a.label, v=versions.text(version))

    def problems(self):
        found = dict(self.watcher.problems)  # the watcher may change it meanwhile
        return [self.problem(agents.BY_NAME[name], kind, version) for name, (kind, version) in found.items()]

    def tell(self, kind, session, seconds):
        if kind != "waiting" and self.config["history"]:
            line = {"t": int(time.time()), "agent": session.agent, "project": session.project, "seconds": round(seconds), "result": kind}
            try:
                with open(paths.HISTORY, "a", encoding="utf-8") as f:
                    f.write(json.dumps(line, ensure_ascii=False) + "\n")
            except OSError:
                pass
        if kind == "done" and seconds < self.config["notify_after"]:
            return  # you were probably still looking
        if self.config["sound"]:
            notify.play(kind)
        if self.config["notifications"]:
            text = {"waiting": _("Approval or answer needed"), "done": _("Finished in {time}", time=duration(seconds)),
                    "error": _("It stopped before the end")}[kind]
            others = len(self.tracker.active(time.monotonic())) - 1
            if others > 0:
                text += " · " + _("{n} other(s) in progress", n=others)
            self.notifier(_(TITLES[kind], who=self.label(session)), (session.project + " · " if session.project else "") + text)

    @staticmethod
    def label(session):
        a = agents.BY_NAME.get(session.agent)
        return a.label if a else session.agent

    def rows(self):
        """Sessions in progress, most urgent first. Two alike (same CLI, same project) get a number, in order of arrival."""
        now = time.monotonic()
        alike = {}
        for s in self.tracker.sessions.values():
            alike.setdefault((s.agent, s.project), []).append(s)
        out = []
        for state, s in self.tracker.active(now):
            twins = alike[s.agent, s.project]
            out.append({"agent": self.label(s) + (" #%d" % (twins.index(s) + 1) if len(twins) > 1 else ""),
                        "project": s.project, "state": state,
                        "seconds": int(now - (s.started if state == "working" and s.started else s.since))})
        return out

    def status(self):
        return {"state": self.state, "companion": self.companion.name, "sessions": self.rows()[:20],
                "count": len(self.tracker.active(time.monotonic())), "problems": self.problems()}

    # ---- menu, shared by every system: "-" or {"label", "id", "check", "items"}; no id = plain text
    def menu(self):
        rows = [{"label": "%s%s — %s, %s" % (r["agent"], " · " + r["project"] if r["project"] else "", _(WORDS[r["state"]]).lower(),
                                             duration(r["seconds"]))} for r in self.rows()[:8]]
        if len(self.rows()) > 8:
            rows.append({"label": _("and {n} more", n=len(self.rows()) - 8)})
        rows += [{"label": "⚠ " + p} for p in self.problems()]
        lang = language()
        return (rows or [{"label": _("No session in progress")}]) + [
            "-",
            {"label": _("Companion"), "items": [{"label": c.label(lang), "id": "companion:" + n, "check": n == self.companion.name}
                                                for n, c in companions.available().items()]},
            {"label": _("Size"), "items": [{"label": "× %d" % z, "id": "zoom:%d" % z, "check": z == self.config["zoom"]} for z in (1, 2, 3, 4)]},
            {"label": _("Notifications"), "id": "toggle:notifications", "check": self.config["notifications"]},
            {"label": _("Agent counter"), "id": "toggle:counter", "check": self.config["counter"]},
            {"label": _("Sound"), "id": "toggle:sound", "check": self.config["sound"]},
            "-",
            {"label": _("Back to the corner"), "id": "corner"},
            {"label": _("Clear the current state"), "id": "clear"},
            "-",
            {"label": _("Quit"), "id": "quit"},
        ]

    def act(self, choice):
        """Runs a menu entry. Returns False when it is time to quit."""
        what, _s, value = choice.partition(":")
        if what == "quit":
            return False
        if what == "companion":
            self.companion = self.pick(value)
            self.save(companion=self.companion.name)
            self.changed = True
        elif what == "zoom":
            self.save(zoom=int(value))
            self.changed = True
        elif what == "toggle":
            self.save(**{value: not self.config[value]})
        elif what == "clear":
            self.tracker.sessions.clear()
            self.watcher.wake.set()
        elif what == "corner":
            self.corner = True
        return True
