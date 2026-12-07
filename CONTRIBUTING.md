# Contributing / Mitmachen

Thanks for your interest! Please report bugs, ideas and questions via
[issues and discussions](https://github.com/VoxellabDE/Tuxdex/issues/new/choose) – in English or German.
Don't report security issues publicly; follow [SECURITY.md](SECURITY.md) instead.

*Deutsch: Fehler, Ideen und Fragen bitte über die Issues und Discussions melden (Deutsch oder Englisch).
Sicherheitslücken nicht öffentlich melden, sondern wie in SECURITY.md beschrieben.*

## Development setup

```bash
sudo pacman -S --needed pyside6 qt6-svg python-pytest ruff shellcheck
git clone https://github.com/VoxellabDE/Tuxdex.git && cd Tuxdex
python tuxdex.py            # run straight from the clone
```

## Before every pull request

```bash
ruff check .                 # linter: duplicate/undefined names, unused variables
python -m pytest             # start-up test of every module + logic tests (no screen, no root)
shellcheck install.sh
tools/release.py check       # version, badges, changelogs and checksums agree
```

The same checks run in CI. Please open pull requests against the **`develop`** branch.

## What we care about

- Structure and rules are described in [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) (German). In short: commands
  as lists, root only via `sudo -n` after consent, long work in the background, record caught errors with
  `log_caught(...)`.
- Write new logic (parsers, decisions) as free functions and test it in `tests/test_logic.py`.
- UI strings in the source are German; add the **English text** to `tuxdex_i18n.py`
  (`python tools/i18n_extract.py` shows what is missing). English is the default language of the app.
- Changes to `tuxdex.py` belong in the changelog – `CHANGELOG.md` (English) and `CHANGELOG.de.md` (German).
  The release process is described in [docs/RELEASE.md](docs/RELEASE.md) (German).

## License

By contributing you agree that your contribution is released under the [GPL-3.0-or-later](LICENSE).
