# Instructions for AI agents

## Installing Attelage for a user

Attelage changes the hook settings of the user's AI CLIs, so show them the changes before saving anything.

1. Get the code if you only have a link: `git clone https://github.com/akisch01/attelage` into a temporary folder. The installer makes its own copy, so the folder can be deleted afterwards.
2. From that folder, preview: `python3 run.py install --dry-run` (Windows: `py run.py install --dry-run`). It detects the CLIs on this computer and writes nothing.
3. Tell the user which files would change and what is added. Ask whether to go ahead, and with which companion (`python3 run.py companion` lists them).
4. Once they agree: `python3 run.py install --yes --companion <name>`. To connect only some CLIs, add `--agents claude,codex`.
5. Check with `python3 run.py doctor`.
6. Tell the user:
   - which commands start and stop the companion (the installer prints them);
   - to restart the sessions that are already open in their CLIs;
   - if Codex is connected, to trust the new hooks when Codex asks at its next start. This is their decision: never do it for them, and never use a flag that skips that review.

If a CLI is too old, the installer says so. Updating a CLI is the user's decision: ask first, then `python3 run.py update --agents <name> --yes`.

If something is missing (Tkinter on Linux, Apple's command line tools on macOS), the installer says what to install before it changes anything. Do not edit the hook files by hand, and never turn off a security setting to make it work.

To remove everything: `python3 run.py uninstall`.

## Working on the code

- Python 3.8+, standard library only. Pillow is needed only to redraw the companions.
- `attelage/hook.py` runs on every event of every CLI. Keep it tiny; it must always exit with code 0, print only what the CLI requires, and never send prompts, commands or code.
- Never write a settings file without a visible diff, the user's agreement and a backup.
- When a CLI changes its hooks: adapt `attelage/agents.py`, set the oldest version that works in `need`, and the newest one checked in `attelage/versions.py`.
- Tests: `python3 -m unittest discover -s tests`. Redraw the companions: `python3 tools/draw/build.py`.
- How each CLI is connected, and its limits: `docs/how-it-works.md`.
