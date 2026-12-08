# Changelog

All notable changes per milestone release. Format: Added / Changed / Fixed.

## [Unreleased]

### Added
- Obsidian plugin skeleton (`executive-assistant`): a ribbon icon and a command open a tab with a live note count (React inside Obsidian's `ItemView`).
- `scripts/make_sample_vault.py`: fake vault with 2,000 notes in the real vault's shape, plus the expected task counts for M1 checks.
- Lint guard (`npm run lint`): no vault writes, no network calls, allow-listed imports.
- GitHub Actions workflow `plugin.yml`: lint and build on every push; on `v*` tags, an attested Release with the zip and the three plugin files.

### Removed
- Windows app code (FastAPI backend, pywebview launcher, React/Vite hello screen, PyInstaller recipe, Windows build workflow). IT blocks the unsigned `.exe`; plan v2 delivers an Obsidian plugin instead. The old code stays readable at tag `v0.0.1`.

## [v0.0.1] — 2026-11-26 — M0 test build
First Windows build, released early so the `.exe` can be tested on the work laptop (M0 de-risk spike).

### Added
- Desktop launcher: FastAPI backend on a free `127.0.0.1` port, shown in a pywebview window.
- React 19 + Tailwind 4 hello screen that checks the backend (`/api/health`).
- PyInstaller build recipe (`executive_assistant.spec`, onedir).
- GitHub Actions workflow that builds the Windows app and publishes a Release on `v*` tags.
- Project docs: plan, decisions, progress, lessons; conda env with Python 3.12, Node and `gh`.
