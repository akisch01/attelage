import json
import os
import socket
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from attelage import agents, companions, hook, i18n, paths, state  # noqa: E402


class States(unittest.TestCase):
    def setUp(self):
        self.t, self.now = state.Tracker(), 1000.0

    def send(self, e, key="x", sub=None, s="a", agent="claude", after=1, late=False):
        self.now += after
        self.news = self.t.receive({"e": e, "k": key, "sub": sub, "s": s, "agent": agent, "t": 1 if late else self.now}, self.now)
        return self.t.shown(self.now)

    def shown(self, after=0):
        return self.t.shown(self.now + after)

    def test_a_simple_turn(self):
        self.assertEqual(self.send("prompt"), "working")
        self.assertEqual(self.send("tool_ok"), "working")
        self.assertEqual(self.send("done", after=40), "done")
        self.assertEqual((self.news[0], self.news[2]), ("done", 41))
        self.assertEqual(self.shown(state.PARTY + 1), "idle")

    def test_parallel_tools_do_not_hide_a_pending_approval(self):
        self.send("prompt")
        self.assertEqual(self.send("ask", "A"), "waiting")
        self.assertEqual(self.send("tool_ok", "B"), "waiting")
        self.assertEqual(self.send("tool_ok", "C", sub="helper"), "waiting")
        self.assertEqual(self.send("tool_ok", "A"), "working")

    def test_other_clis_release_on_any_tool(self):
        self.send("prompt", agent="codex")
        self.assertEqual(self.send("ask", "A", agent="codex"), "waiting")
        self.assertEqual(self.send("tool_ok", "B", agent="codex"), "working")

    def test_a_failed_tool_is_a_hiccup_a_failed_turn_is_not(self):
        self.send("prompt")
        self.assertEqual(self.send("tool_fail"), "error")
        self.assertEqual(self.shown(state.HICCUP + 1), "working")
        self.assertEqual(self.send("fail"), "error")
        self.assertEqual(self.shown(600), "error")
        self.assertEqual(self.send("prompt"), "working")

    def test_late_and_background_messages_do_not_restart_a_finished_turn(self):
        self.send("prompt")
        self.send("done")
        self.assertEqual(self.send("tool_ok", late=True, after=20), "idle")
        self.assertEqual(self.send("tool_ok", sub="helper"), "idle")

    def test_priorities_between_sessions(self):
        self.send("prompt", s="1")
        self.send("prompt", s="2", agent="codex")
        self.assertEqual(self.send("ask", s="1"), "waiting")
        self.assertEqual(self.send("done", s="2"), "waiting")
        self.assertEqual(self.send("interrupt", s="1"), "done")
        self.assertEqual(self.send("end", s="2"), "idle")

    def test_an_old_error_does_not_hide_other_sessions(self):
        self.send("prompt", s="1")
        self.assertEqual(self.send("fail", s="1"), "error")
        self.assertEqual(self.send("prompt", s="2"), "error")
        self.assertEqual(self.shown(state.PARTY + 1), "working")
        self.assertEqual(self.send("end", s="2", after=60), "error")

    def test_forgets_dead_sessions(self):
        self.send("prompt")
        self.assertEqual(self.shown(state.FORGET_WORKING + 1), "idle")

    def test_notifies_once_per_wait(self):
        self.send("prompt")
        self.send("ask", "A")
        self.assertEqual(self.news[0], "waiting")
        self.send("ask_any")
        self.assertIsNone(self.news)


class Hook(unittest.TestCase):
    def test_translations(self):
        t = hook.translate
        self.assertEqual(t("claude", {"hook_event_name": "Stop", "session_id": "s"})[0], "done")
        self.assertIsNone(t("claude", {"hook_event_name": "PostToolUseFailure", "is_interrupt": True}))
        self.assertIsNone(t("claude", {"hook_event_name": "SomethingNew"}))
        self.assertEqual(t("cortex", {"hook_event_name": "PostToolUse", "tool_response": {"exit_code": 2}})[0], "tool_fail")
        self.assertEqual(t("gemini", {"hook_event_name": "BeforeAgent", "session_id": "s"})[0], "prompt")
        self.assertEqual(t("gemini", {"hook_event_name": "AfterTool", "tool_response": {"error": "x"}})[0], "tool_fail")
        self.assertEqual(t("copilot", {"sessionId": "s", "recoverable": True}, "errorOccurred")[:2], ("fail", "s"))
        for why, e in (("NO_TOOL_CALL", "done"), ("ERROR", "fail"), ("USER_CANCELED", "interrupt")):
            m = t("antigravity", {"conversationId": "c", "terminationReason": why, "workspacePaths": ["/w/app"]}, "Stop")
            self.assertEqual((m[0], m[1], m[4]), (e, "c", "/w/app"))

    def test_same_question_same_key(self):
        a = hook.translate("claude", {"hook_event_name": "PreToolUse", "tool_name": "AskUserQuestion", "tool_input": {"q": 1}})
        b = hook.translate("claude", {"hook_event_name": "PostToolUse", "tool_name": "AskUserQuestion", "tool_input": {"q": 1, "answers": 2}})
        self.assertEqual(a[3], b[3])

    def run_hook(self, folder, args, data):
        target = os.path.join(folder, "hook.py")
        with open(hook.__file__, "rb") as f, open(target, "wb") as g:
            g.write(f.read())
        return subprocess.run([sys.executable, "-I", "-S", target, *args], input=data, capture_output=True, timeout=30)

    def test_sends_no_content_and_never_fails(self):
        with tempfile.TemporaryDirectory() as d, socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.bind(("127.0.0.1", 0))
            s.settimeout(5)
            payload = json.dumps({"hook_event_name": "PostToolUse", "session_id": "private-id", "cwd": "C:\\work\\my-app",
                                  "tool_name": "Bash", "tool_input": {"command": "secret-command"}}).encode()
            r = self.run_hook(d, ["codex"], payload)  # companion not running
            self.assertEqual((r.returncode, r.stdout, r.stderr), (0, b"{}", b""))
            with open(os.path.join(d, "port"), "w") as f:
                f.write("%d token" % s.getsockname()[1])
            r = self.run_hook(d, ["claude"], payload)
            self.assertEqual((r.returncode, r.stdout, r.stderr), (0, b"", b""))
            packet = s.recv(4096)
            self.assertNotIn(b"secret", packet)
            self.assertNotIn(b"private-id", packet)
            self.assertEqual(json.loads(packet)["p"], "my-app")
            for bad in (b"", b"not json", b"[]"):
                r = self.run_hook(d, ["claude"], bad)
                self.assertEqual((r.returncode, r.stdout, r.stderr), (0, b"", b""))
            self.assertEqual(self.run_hook(d, ["antigravity", "Stop"], b"{}").stdout, b'{"decision":"stop"}')


class Adapters(unittest.TestCase):
    def in_temp(self, agent, original):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        path = os.path.join(d.name, "sub", "file.json")
        os.makedirs(os.path.dirname(path))
        if original is not None:
            with open(path, "wb") as f:
                f.write(original)
        p = mock.patch.object(agent, "path", lambda: path)
        p.start()
        self.addCleanup(p.stop)
        return path

    def test_every_cli_round_trip(self):
        mine = {"hooks": {"Stop": [{"hooks": [{"type": "command", "command": "echo mine"}]}]}, "statusLine": {"command": "é"}}
        for a in agents.ALL:
            for original in (None, json.dumps(mine, indent=4, ensure_ascii=False).replace("\n", "\r\n").encode()):
                if isinstance(a, agents.OwnFile) and original:
                    continue
                with self.subTest(a.name, original=bool(original)), mock.patch.object(agents.Claude, "oldest", lambda s: (9, 0, 0)):
                    path = self.in_temp(a, original)
                    before, after, _d = a.plan(True)
                    self.assertEqual(before, original)
                    with open(path, "wb") as f:
                        f.write(after)
                    self.assertTrue(a.connected())
                    self.assertEqual(a.plan(True)[1], after, "installing twice changes nothing")
                    gone = a.plan(False)[1]
                    if original:
                        self.assertEqual(json.loads(gone), mine)
                        self.assertIn(b"\r\n    ", gone)
                        self.assertIn("é".encode(), after)
                    else:
                        self.assertIsNone(gone if gone is None or json.loads(gone) else None)

    def test_replaces_the_prototype(self):
        old = {"hooks": {"Stop": [{"hooks": [{"command": "p", "args": ["-I", "C:\\Users\\x\\AppData\\Local\\AneCocher\\hook.py"]}]},
                                  {"hooks": [{"command": "C:/p.exe -I -S C:/AneCocher/hook.py cortex"}]}]}}
        self.assertEqual(agents.strip(old), {})

    def test_refuses_what_it_cannot_write_back(self):
        a = agents.BY_NAME["gemini"]
        for bad in (b"{// comment\n}", b"[]", b'{"a": 1, "a": 2}'):
            self.in_temp(a, bad)
            with self.assertRaises(agents.Refused):
                a.plan(True)

    def test_old_claude_code_never_sees_new_events(self):
        a = agents.Claude()
        for version, there in (((2, 1, 200), False), (None, False), ((2, 1, 335), True)):
            a._oldest = version
            self.assertEqual("Interrupt" in a.add({})["hooks"], there)
        a._oldest = (2, 0, 0)
        with self.assertRaises(agents.Refused):
            a.add({})


class Companions(unittest.TestCase):
    def test_built_in_companions_are_valid(self):
        root = os.path.join(paths.PACKAGE, "companions")
        names = sorted(os.listdir(root))
        self.assertGreaterEqual(len(names), 8)
        for n in names:
            c = companions.Companion(os.path.join(root, n))
            self.assertTrue(c.title["en"] and c.title["fr"] and c.author and c.license)

    def test_rejects_a_wrong_sheet(self):
        with tempfile.TemporaryDirectory() as d:
            folder = os.path.join(d, "bad")
            os.makedirs(folder)
            with open(os.path.join(folder, "companion.json"), "w") as f:
                json.dump({"title": {"en": "Bad"}}, f)
            with open(os.path.join(folder, "sheet.png"), "wb") as f:
                f.write(b"\x89PNG\r\n\x1a\n" + b"\0" * 30)
            with self.assertRaises(ValueError):
                companions.Companion(folder)


class Language(unittest.TestCase):
    def test_same_placeholders_in_french(self):
        import re
        for en, fr in i18n.FR.items():
            self.assertEqual(sorted(re.findall(r"{\w+}", en)), sorted(re.findall(r"{\w+}", fr)), en)

    def test_duration(self):
        self.assertEqual([i18n.duration(s) for s in (5, 65, 600, 7260)], ["5 s", "1 min 05 s", "10 min", "2 h 01"])


if __name__ == "__main__":
    unittest.main()
