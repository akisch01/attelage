---
name: setup
description: Install, update, repair or uninstall the Attelage desktop companion. Use when the user asks to set up or remove Attelage.
---

Attelage lives in `${CLAUDE_PLUGIN_ROOT}`. Follow the section "Installing Attelage for a user" of `${CLAUDE_PLUGIN_ROOT}/AGENTS.md`.
Run every command as `python3 "${CLAUDE_PLUGIN_ROOT}/run.py" <command>` (on Windows: `py "${CLAUDE_PLUGIN_ROOT}/run.py" <command>`).

- Update: run the installation again.
- Repair: run `doctor`, then fix what it reports.
- Uninstall: show the user what `uninstall` will remove, and run `uninstall --yes` only once they agree. Do this before removing the plugin itself.
