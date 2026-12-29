---
name: companion
description: Start, stop or change the Attelage desktop companion.
argument-hint: "[start | stop | demo | status | stats | <companion name>]"
disable-model-invocation: true
---

The user typed: $ARGUMENTS

Run one command, as `python3 "${CLAUDE_PLUGIN_ROOT}/run.py" <command>` (on Windows: `py "${CLAUDE_PLUGIN_ROOT}/run.py" <command>`):

- `start`, `stop`, `demo`, `status`, `stats`, `versions`, `doctor`: run it as is.
- `update`: run `versions`, tell what would be updated, and once they agree run `update --yes`.
- the name of a companion: `companion <name>`.
- nothing: `companion`, which lists them, then ask which one they want.

If it says Attelage is not installed yet, offer to run `/attelage:setup`. Reply in one short sentence.
