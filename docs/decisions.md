# Decision log

| Date | Decision | Why | Alternatives rejected |
|---|---|---|---|
| 2026-11-26 | Builder mode: Claude writes the code | Tool for daily work; quality and speed first | Learning mode |
| 2026-11-26 | Build our own app, not Obsidian plugins | Your choice: custom UI, full control | Tasks/Dataview/AI-chat plugins |
| 2026-11-26 | Local-first AI, Haiku opt-in fallback | Work data stays on the laptop by default | Cloud-only |
| 2026-11-26 | Windows `.exe` built by GitHub Actions, not committed to Git | PyInstaller can't cross-compile from macOS; binaries bloat the repo | Commit the `.exe`; build on the work laptop |
| 2026-11-26 | Tasks parsed deterministically (no AI) | `[ ]`/`[X]` + folder date is structured data | LLM extraction |
| 2026-11-26 | Python 3.12 | Your choice | 3.11, 3.13 |
| 2026-11-26 | Accepted Anaconda ToS for `defaults` | Your choice | conda-forge |
| 2026-11-26 | secondBrain paused | Your choice, to focus on this project | Run both in parallel |
| 2026-11-26 | Plan approved; desktop stack **A**: FastAPI + React/Tailwind in pywebview, PyInstaller on a GitHub Actions Windows runner | Best UI control; data/AI logic stays in Python | B (Flet), C (Tauri + Python sidecar) |
| 2026-11-26 | Node.js installed inside the conda env, not globally | One env per project rule | Homebrew global Node |
| 2026-11-26 | PyInstaller "onedir" (folder + exe), zipped for download | Faster start than one-file exe, which unpacks itself on every launch | `--onefile` |
| 2026-11-26 | Release via `gh release create` in the workflow | Uses the CLI already on GitHub runners; no third-party action | softprops/action-gh-release |
| 2026-11-26 | Public repo; commits use GitHub noreply email | Your choice; keeps your personal email out of public history | Private repo; keep iCloud email |
| 2026-11-26 | Windows build runs only from `main` (release time) | Your choice; `main` stays release-only | Build on every push to develop; develop as default branch |
| 2026-11-29 | Deliver as **our own Obsidian plugin**, not a Windows `.exe`. Supersedes "not Obsidian plugins" and stack A (both 2026-11-26). Details in plan v2, **approved 2026-12-09** | Your choice, after the work laptop blocked the unsigned `.exe`. Obsidian is already there; a plugin has no `.exe` or installer, and one we write ourselves keeps the custom UI and control | Run from source with company Python; Microsoft Store package; paid code signing |
| 2026-12-09 | Plan v2 D1–D5: esbuild; plain CSS with Obsidian's variables; keep M2 as the ranked index; remove the `.exe` code from `develop` (kept at tag `v0.0.1`); M0 → Sun 20 Dec, M4 → Sun 14 Feb | Your approval of the recommendations in plan v2 §8 | Vite (D1); Tailwind (D2, loses to Obsidian's un-layered CSS); drop M2 (D3); keep the `.exe` code (D4) |
