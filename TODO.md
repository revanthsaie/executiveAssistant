# TODO

## Current milestone: M0 — De-risk spike (target Sun 2026-11-30)
Done when: a "hello" `.exe` built by GitHub Actions opens on the work laptop, and Ollama runs one prompt there.

- [x] Project skeleton + Git
- [x] Conda env `executiveAssistant` (Python 3.12.16)
- [x] Plan approved (stack A)
- [ ] Your answers to plan §8 open questions 1–4 (needed before the sample vault task)
- [ ] Fake sample vault generator
- [x] Minimal FastAPI + pywebview "hello" window on the Mac (+ PyInstaller spec test-built on Mac)
- [x] Actions workflow written (`.github/workflows/build-windows.yml`)
- [x] Public GitHub repo, `main` + `develop` pushed
- [x] M0 release PR #1 merged, tag `v0.0.1`, Windows build OK (~1.5 min, 17 MB zip)
- [ ] You: run the `.exe` on the work laptop; install Ollama, run one prompt
  - **Blocked 2026-11-29:** the laptop doesn't allow the unsigned `.exe`. Waiting on IT; don't run the app another way before they answer.
  - [ ] You: send the IT request (is the app allowed, how may it run, Ollama, Haiku)
  - [ ] Pick the delivery route from IT's answer, log it in `decisions.md`, re-test
