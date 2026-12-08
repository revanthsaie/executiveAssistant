# TODO

## Current milestone: M0 — De-risk spike (target Sun 2026-12-20)
Plan v2 (Obsidian plugin), approved 2026-12-09. Details in [docs/plan.md](docs/plan.md) §7.
Done when: a "hello" view opens in Obsidian **on the work laptop** and shows the note count. Ollama runs one prompt there, or IT has said no to it.

- [x] 1. Approve plan v2 (D1–D5), 2026-12-09
- [ ] 2. **You:** send the IT request (self-written plugin, community plugins on, Ollama, Haiku). On the laptop, note the Community plugins state and the Obsidian version. Nothing goes on the laptop before IT's yes
- [x] 3. Install Obsidian on the Mac (1.15.1 via Homebrew, 2026-12-09)
- [x] 4. Fake vault generator, `scripts/make_sample_vault.py` (plan §2)
- [x] 5. Plugin skeleton: manifest, esbuild, React hello view with the note count
- [x] 6. Load it in Obsidian on the Mac and check it (2026-12-09: dev and release builds, 2,000 notes, live count)
- [x] 7. Lint check: no write calls, no network calls (`npm run lint`)
- [x] 8. Retire the `.exe` code (plan §10); update README, `environment.yml`, `.gitignore`
- [ ] 9. Release workflow: zip of the three files + attestation; release `v0.0.2`
  - [x] Workflow `.github/workflows/plugin.yml` written, steps dry-run locally
  - [ ] Release `v0.0.2`: push `develop`, PR `develop` → `main`, tag (each needs your OK)
- [ ] 10. **After IT's yes:** install on the laptop, open the view, run one Ollama prompt if allowed

Open questions: plan §8 (IT answers, laptop plugin state and version, Claude access, vault sync).

## Done before plan v2 (v1, Windows `.exe`)
- [x] Project skeleton + Git, conda env `executiveAssistant` (Python 3.12.16)
- [x] FastAPI + pywebview "hello" window, Actions Windows build, public repo, release `v0.0.1` (PR #1)
- [x] Plan §8 Q1: folders and task format (2026-11-29)
- [x] Laptop test of `v0.0.1`: **blocked by IT** (2026-11-29). Route changed to an Obsidian plugin
