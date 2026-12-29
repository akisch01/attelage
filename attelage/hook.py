"""Messenger run by the hooks of every supported CLI:  python -I -S hook.py <agent> [event]

It sends one tiny UDP packet to the companion, on this machine only (127.0.0.1), and always exits with code 0,
so it can neither block nor influence the assistant.
Prompts, commands and code are never sent: only the event name, the project folder's name and fingerprints.
"""
import sys

# The user's answer is added to the input of these tools afterwards, so their name alone identifies them.
NAME_ONLY = ("AskUserQuestion", "ExitPlanMode", "ask_user_question", "exit_plan_mode")
CLAUDE_LIKE = {
    "UserPromptSubmit": "prompt", "PermissionRequest": "ask", "PreToolUse": "ask", "Elicitation": "ask",
    "ElicitationResult": "ask_done", "Notification": "ask_any", "PostToolUse": "tool_ok",
    "PostToolUseFailure": "tool_fail", "PostToolBatch": "batch", "Stop": "done", "StopFailure": "fail",
    "Interrupt": "interrupt", "SessionEnd": "end",
}
EVENTS = {
    "claude": CLAUDE_LIKE,
    "codex": CLAUDE_LIKE,
    "cortex": CLAUDE_LIKE,
    "gemini": {"BeforeAgent": "prompt", "AfterAgent": "done", "AfterTool": "tool_ok", "Notification": "ask_any",
               "SessionEnd": "end"},
    "antigravity": {"PreInvocation": "work", "PostToolUse": "tool_ok", "Stop": "done"},
    "copilot": {"userPromptSubmitted": "prompt", "notification": "ask_any", "postToolUse": "tool_ok",
                "postToolUseFailure": "tool_fail", "agentStop": "done", "errorOccurred": "fail", "sessionEnd": "end"},
}
# What each CLI expects on stdout. The others accept silence.
REPLY = {"codex": "{}", "gemini": "{}", "antigravity": "{}"}


def failed(r):
    """Only unambiguous signs of a failed tool: most CLIs do not document the shape of their results."""
    if not isinstance(r, dict):
        return False
    code = r.get("exit_code", r.get("exitCode"))
    return bool(r.get("is_error") is True or r.get("isError") is True or r.get("success") is False or r.get("error")
                or (isinstance(code, int) and code != 0))


def translate(agent, d, event=None, env=()):
    """Turns a CLI's own payload into (event, session, subagent, key, folder), or None if it says nothing useful."""
    name = event or d.get("hook_event_name") or d.get("hookEventName")
    if agent == "claude" and "CORTEX_SESSION_ID" in env:
        return None  # Cortex Code also runs the hooks of ~/.claude/settings.json: its own hook already told us
    if "T3CODE_THREAD_ID" in env and name in ("PermissionRequest", "Notification"):
        return None  # T3 Code answers permissions itself: only real questions wait for the user
    e = EVENTS.get(agent, {}).get(name)
    if not e or d.get("is_interrupt"):
        return None
    if agent == "antigravity":
        call = d.get("toolCall") if isinstance(d.get("toolCall"), dict) else {}
        if e == "tool_ok" and d.get("error"):
            e = "tool_fail"
        if e == "done":
            why = str(d.get("terminationReason", "")).upper()
            e = "interrupt" if "CANCEL" in why else "fail" if "ERROR" in why or d.get("error") else "done"
        paths = d.get("workspacePaths")
        folder = paths[0] if isinstance(paths, list) and paths else d.get("cwd")
        return e, d.get("conversationId"), None, [call.get("name"), call.get("args")], folder
    if agent != "claude" and e == "tool_ok" and failed(d.get("tool_response")):
        e = "tool_fail"
    tool = d.get("tool_name") or d.get("toolName")
    key = [tool, None if tool in NAME_ONLY else d.get("tool_input", d.get("toolArgs"))]
    if name in ("Elicitation", "ElicitationResult"):
        key = "mcp"
    return e, d.get("session_id") or d.get("sessionId"), d.get("agent_id"), key, d.get("cwd")


def main(agent, event=None):
    import time
    now = time.time()
    raw = sys.stdin.buffer.read()
    reply = '{"decision":"stop"}' if (agent, event) == ("antigravity", "Stop") else REPLY.get(agent)
    if reply and sys.stdout:
        sys.stdout.write(reply)  # for Antigravity, any decision but "continue" lets the agent stop normally
        sys.stdout.flush()
    import os
    try:
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "port"), encoding="ascii") as f:
            port, token = f.read().split()
    except (OSError, ValueError):
        return  # the companion is not running
    import hashlib
    import json
    import re
    import socket
    m = translate(agent, json.loads(raw), event, os.environ)
    if not m:
        return

    def fingerprint(x):
        return hashlib.sha256(json.dumps(x, sort_keys=True).encode()).hexdigest()[:16]

    e, session, sub, key, folder = m
    project = re.split(r"[\\/]", str(folder or "").rstrip("\\/"))[-1][:60]
    packet = {"token": token, "agent": agent, "e": e, "s": fingerprint([agent, session]), "sub": sub,
              "k": fingerprint(key), "p": project, "t": now}
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.setblocking(False)
        s.sendto(json.dumps(packet).encode(), ("127.0.0.1", int(port)))


if __name__ == "__main__":
    try:
        main(*sys.argv[1:3])
    except Exception:
        pass
