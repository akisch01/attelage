# Contributing

Thanks for your help! Bug reports, new companions, new CLIs and translations are all welcome.

## Ways to help

- **Draw a companion.** See [docs/creating-a-companion.md](docs/creating-a-companion.md). It must be your own original character: no existing mascots, brands or characters from films, games or books.
- **Connect a CLI.** Add an adapter in `attelage/agents.py` and its events in `attelage/hook.py`, a line in `docs/how-it-works.md`, and tests. Link to the CLI's official hook documentation in the pull request.
- **Report a bug.** Include the output of `attelage doctor`, your system, and the CLI's version.

## Before a pull request

```
python3 -m unittest discover -s tests
python3 run.py install --dry-run
```

- Standard library only: no runtime dependency.
- `hook.py` must stay fast, silent, and always exit with code 0.
- New texts go through `_()` in English, with their French translation in `attelage/i18n.py`.

By contributing, you agree that your code is released under the MIT license and your drawings under CC BY 4.0.

## Be kind

Be respectful and patient, criticize ideas rather than people, and assume good faith. Harassment is not tolerated; maintainers may remove comments or block accounts.
