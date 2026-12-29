"""Turns the events of every session, whatever the CLI, into one state to display."""

STATES = ("working", "waiting", "done", "error", "idle")  # order of the rows in a sprite sheet
PRIORITY = ("waiting", "error", "done", "working")
PARTY = 10              # seconds of celebration
HICCUP = 4              # a tool failed, but the assistant carries on
FORGET_WORKING = 15 * 60  # no news for that long: the session was probably closed
FORGET_ERROR = 30 * 60
FORGET_WAITING = 2 * 3600
FORGET_SESSION = 24 * 3600


class Session:
    def __init__(self, agent, now):
        self.agent, self.project = agent, ""
        self.state, self.since, self.seen, self.started = "idle", now, now, None
        self.asks = {}      # (subagent, key) -> time
        self.hiccup = 0
        self.ended = 0      # wall-clock time of the last end of turn, to ignore messages that arrive late

    def shown(self, now):
        if any(now - t < FORGET_WAITING for t in self.asks.values()):
            return "waiting"
        if now < self.hiccup or (self.state == "error" and now - self.since < FORGET_ERROR):
            return "error"
        if self.state == "done" and now - self.since < PARTY:
            return "done"
        if self.state == "working" and now - self.seen < FORGET_WORKING:
            return "working"
        return "idle"


class Tracker:
    """receive() returns None, or a (kind, session, seconds) worth telling the user about."""

    def __init__(self):
        self.sessions = {}

    def receive(self, m, now):
        e, sub, t, sid = m["e"], m.get("sub"), m.get("t", 0), m["s"]
        if e == "end":
            self.sessions.pop(sid, None)
            return None
        s = self.sessions.get(sid)
        if s is None:
            self.sessions = {k: v for k, v in self.sessions.items() if now - v.seen < FORGET_SESSION}
            s = self.sessions[sid] = Session(m.get("agent", ""), now)
        s.seen = now
        s.project = m.get("p") or s.project
        key, any_ = (sub, m.get("k")), (None, "any")
        # Claude Code tells which call was answered. Elsewhere, any finished tool means the wait is over.
        exact = s.agent in ("claude", "opencode")

        def enter(state):
            s.state, s.since = state, now

        def release(test):
            for k in [k for k in s.asks if test(k)]:
                del s.asks[k]

        def resume():
            # A background subagent, or a message that arrives late, must not restart a finished turn.
            if s.state != "working" and not sub and t > s.ended:
                enter("working")
                s.started = s.started or now

        def finish(state):
            seconds = now - s.started if s.started else 0
            s.ended, s.hiccup, s.started = t, 0, None
            enter(state)
            return seconds

        if e == "prompt":
            release(lambda k: k[0] is None)
            s.hiccup, s.started = 0, now
            enter("working")
        elif e == "work":
            resume()
        elif e == "ask" or (e == "ask_any" and t > s.ended):
            new = not s.asks
            if e == "ask":
                s.asks[key] = now
            elif new:
                s.asks[any_] = now
            if new:
                return "waiting", s, 0
        elif e == "ask_done":
            release(lambda k: k == key)
            resume()
        elif e in ("tool_ok", "tool_fail"):
            release(lambda k: k in (key, any_) or not exact)
            if e == "tool_fail":
                s.hiccup = now + HICCUP
            resume()
        elif e == "batch":
            release(lambda k: k[0] == sub or k == any_)
            resume()
        elif e == "fail" and sub:
            s.hiccup = now + HICCUP
        elif e in ("done", "fail"):
            if sub:
                return None
            release(lambda k: k[0] is None)
            if e == "done" and s.state == "done":
                return None
            return ("done" if e == "done" else "error"), s, finish("done" if e == "done" else "error")
        elif e == "interrupt":
            s.asks.clear()
            finish("idle")
        return None

    def shown(self, now):
        seen = set()
        for s in self.sessions.values():
            state = s.shown(now)
            # A fresh error comes first; an old one must not hide the sessions that are still at work.
            seen.add("old error" if state == "error" and now >= s.hiccup and now - s.since > PARTY else state)
        return next((p for p in PRIORITY if p in seen), "error" if "old error" in seen else "idle")

    def counts(self, now):
        """[(state, how many sessions)], most urgent first. Sessions at rest do not count."""
        states = [state for state, _s in self.active(now)]
        return [(p, states.count(p)) for p in PRIORITY if p in states]

    def active(self, now):
        """Sessions worth listing, most urgent first."""
        rows = [(s.shown(now), s) for s in self.sessions.values()]
        return sorted((r for r in rows if r[0] != "idle"), key=lambda r: PRIORITY.index(r[0]))
