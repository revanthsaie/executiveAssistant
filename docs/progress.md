# Progress log

## 2026-11-26 — Session 1: kick-off + M0 hello window
**Done**
- Requirements gathered (plan §2). Plan **approved with stack A**.
- Skeleton + Git (`main`, `develop`). Conda env `executiveAssistant` (Python 3.12.16, Node 26 inside the env).
- Branch `feature/m0-hello-window`:
  - FastAPI backend (`/api/health`) + pywebview launcher on a free 127.0.0.1 port.
  - React 19 + Tailwind 4 hello screen (Vite builds to `frontend/build`).
  - Verified on the Mac: window opened; UI shows backend + Python checks green.
  - PyInstaller spec test-built on the Mac (38 MB folder); built binary serves API + UI. Cold start took several seconds.
  - GitHub Actions workflow for the Windows build (not run yet: no GitHub repo).
- secondBrain marked paused.

- Merged `feature/m0-hello-window` → `develop`. Commits rewritten (before first push) to the GitHub noreply email.
- Public repo created: https://github.com/revanthsaie/executiveAssistant (`main`, `develop` pushed).
- First Windows build NOT run: manual runs need the workflow on `main`. You chose to build at the M0 release (develop → main PR).

- PR #1 `develop` → `main` merged; tag `v0.0.1` pushed. Windows build **passed in ~1.5 min**; Release has `ExecutiveAssistant-windows.zip` (17 MB): https://github.com/revanthsaie/executiveAssistant/releases/tag/v0.0.1

**Where we stopped:** M0 laptop test (only you can do it).

**Next steps**
1. On the work laptop: download the zip from the Release → unzip → run `ExecutiveAssistant\ExecutiveAssistant.exe`. Expect a window with 3 green checks (`... on Windows`). Note the startup time and any SmartScreen/IT prompt.
2. Same laptop: install Ollama (if allowed), run `ollama run llama3.2:3b "hello"`, note how long the answer takes.
3. Answer plan §8 Q1–3 (fake folder tree, Claude key access, Ollama allowed?). Then M0 is done and M1 (task dashboard) starts.

## 2026-11-29 — Session 2: laptop test blocked
**Done**
- Laptop test of `v0.0.1`: **blocked by IT, no option to continue.** Not worked around.
- Cause: the `.exe` is unsigned (the workflow has no signing step). Plan §2 took "unsigned `.exe` is OK" as given, so the first risk in plan §9 has happened.
- Likely next failure, **not tested on our build**: Explorer's Extract All marks every file as downloaded, and .NET Framework refuses marked DLLs, so pywebview (via pythonnet) crashes at start. Same stack, same crash: [dragonballls/AutoRewarder#12](https://github.com/dragonballls/AutoRewarder/pull/12), [abrignoni/GLEAPP#199](https://github.com/abrignoni/GLEAPP/pull/199). Session 1's laptop steps missed "unblock the zip before extracting".
- Paid signing is not a quick fix: new files still get the warning until reputation builds ([Microsoft signing options](https://learn.microsoft.com/en-us/windows/apps/package-and-deploy/code-signing-options)).
- You chose a new route: **our own Obsidian plugin** (logged in `decisions.md`, lesson in `lessons.md`).
- Plan §8 Q1 answered: `[ ] task` without a dash; mostly in date folders, some in other notes; date folders hold notes and subfolders. Community plugins state on the laptop unknown.
- Checked the plugin route against Obsidian's docs and API types (1.14.4), then drafted plan v2. Main finding: Obsidian recognises only list items as tasks, so dash-less lines need our own parser.
- Obsidian is not installed on the Mac.
- IT request drafted in chat (now about the plugin). Kept out of this repo because the repo is public.

**Where we stopped:** plan v2 (Obsidian plugin) is drafted and waits for your approval. No code written.

**Next steps**
1. You: approve plan v2 or change D1–D5 (plan §8).
2. You: send the IT request, and on the laptop note the Community plugins state and the Obsidian version. Nothing goes on the laptop before IT's yes.
3. You: install Obsidian on the Mac. Then Claude builds the fake vault generator and the plugin skeleton (M0 tasks 4–5).

## 2026-12-09 — Session 3: route confirmed, dates moved
**Done**
- You confirmed the route: **Obsidian plugin** (other options re-listed: browser page, signed `.exe`, Store package, no code).
- Plan v2 dates moved two weeks because 6 Dec passed: M0 20 Dec, M1 27 Dec, M2 10 Jan, M3 31 Jan, M4 14 Feb. Removed a stray typo line from the plan.
- **Behind:** M0 was due 30 Nov. Plan v2 is still not approved.

- **Plan v2 approved** with all recommended picks (D1–D5). TODO.md now lists plan v2's M0 tasks.

**Where we stopped:** plan v2 approved, M0 due Sun 20 Dec. No code written.

**Next steps**
1. You: send the IT request; on the laptop, note the Community plugins state and the Obsidian version.
2. You: install Obsidian on the Mac. Then Claude starts M0 tasks 4–5.

## 2026-12-09 — Session 3 (cont.): M0 code tasks
**Done** (one branch per task, stacked on `develop`, all committed locally, nothing pushed)
- Task 8: retired the `.exe` code (`chore/retire-exe-code`). Still readable at tag `v0.0.1`.
- Task 4: `scripts/make_sample_vault.py` (`feature/sample-vault`). 2,000 notes in 0.2 s, deterministic per seed and end date, refuses folders it didn't create, writes expected counts to `.fake-vault.json`.
- Task 5: plugin skeleton (`feature/plugin-skeleton`). Build 225 KB minified. Loaded in Node with a stubbed Obsidian API: registers the view, ribbon icon and command, opens a tab. **React rendering not yet seen in Obsidian** (task 6).
- Task 7: lint guard (`chore/read-only-lint`). Caught all 14 deliberate violations in a throwaway test file.
- Task 9 (workflow only): `.github/workflows/plugin.yml` (`chore/release-workflow`). Build and zip steps dry-run locally; the workflow itself runs only after a push.
- README, CHANGELOG, TODO updated (`docs/m0-plugin-readme`).
- Versions: TypeScript 6.0.3, not 7, because typescript-eslint 8.75 supports `<6.1`. npm's install-script prompt: esbuild's postinstall denied (not needed; its binary comes from an optional package).

- `develop` fast-forwarded to `fae8f3e` (your OK).
- Task 3: Obsidian 1.15.1 installed on the Mac with Homebrew (your OK).
- Task 6: **passed.** Opened `sample_vault/` in Obsidian, trusted it, clicked the ribbon icon: the tab shows **2,000 notes**. Adding a note made it 2,001, removing it 2,000 again. The minified release build (`build/`) shows the same after a reload, and the tab is restored on reload.

**Where we stopped:** M0 code is done and checked on the Mac. Left: task 2 (IT request), the `v0.0.2` release, and task 10 (laptop, after IT's yes).

**Next steps**
1. You: send the IT request; note the laptop's Community plugins state and Obsidian version.
2. Push `develop` (first run of `plugin.yml`), then PR `develop` → `main` and tag `v0.0.2`. Each needs your OK.
3. After IT's yes: task 10 on the laptop.
