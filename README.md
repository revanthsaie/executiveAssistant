# Executive Assistant

An Obsidian plugin for a work vault: every task at a glance, fast note search, and "ask my vault" answers from a local AI model. **Read-only**: it never changes your notes.

> Status: **M0 (de-risk spike)**. Today it opens a tab with a live note count. The task dashboard arrives in M1. Plan: [docs/plan.md](docs/plan.md).

## Why
Work notes live in a growing Obsidian vault (dated `YYYY-MM-DD` folders, `[ ]`/`[X]` task lines without a dash). Obsidian only sees tasks written as list items, so these get lost across folders, and the right note is hard to find when it's needed.

## Architecture
```mermaid
flowchart LR
    V[("Vault<br/>.md notes")] -- read only --> R["vaultReader<br/>(only code that touches the vault)"]
    R --> UI["Dashboard tab<br/>React"]
    R -. "M1" .-> T["taskParser → taskIndex"] -.-> UI
```
More in [docs/plan.md §4](docs/plan.md#4-architecture).

## How to run (Mac, development)
```bash
conda env create -f environment.yml   # first time only
conda activate executiveAssistant
npm install                           # first time only
npm run vault                         # fake vault with 2,000 notes in sample_vault/
npm run dev                           # builds into the fake vault and watches
```
Then in Obsidian: **Open folder as vault** → `sample_vault/` → Settings → Community plugins → **Turn on community plugins** → enable *Executive Assistant*. Click the ✓-list icon in the ribbon, or run **Executive Assistant: Open dashboard** from the command palette. After a code change, turn the plugin off and on again to reload it.

| Command | What it does |
|---|---|
| `npm run vault` | (Re)generates the fake vault. Refuses to touch any folder it didn't create |
| `npm run dev` | esbuild watch → `sample_vault/.obsidian/plugins/executive-assistant/` |
| `npm run lint` | ESLint, including the read-only and no-network guard |
| `npm run build` | Type-check, then a minified build in `build/` |
| `npm run check` | Lint + build, as CI runs it |

## Safety rules (enforced by `npm run lint`)
- No vault writes anywhere in `src/`; only `src/obsidian/vaultReader.ts` may reach `app.vault`.
- No network code (fetch, XHR, WebSocket, `requestUrl`) before M3.
- Imports are allow-listed: relative files, `obsidian` and React.
- No real notes in this repo, ever. Development uses the generated fake vault.

## Releases
GitHub Actions ([plugin.yml](.github/workflows/plugin.yml)) lints and builds every push. A `v*` tag publishes a Release with `executive-assistant.zip` (`main.js`, `manifest.json`, `styles.css`) plus a build attestation. To install: unzip into `<vault>/.obsidian/plugins/`. **The work laptop waits for IT's written yes.**

Check a download came from this repo's build:
```bash
gh attestation verify executive-assistant.zip --repo revanthsaie/executiveAssistant
```

## Project layout
```
src/main.ts                  plugin entry: view, ribbon icon, command
src/obsidian/vaultReader.ts  the only module that touches the vault (read-only)
src/core/                    logic without Obsidian imports (task parser in M1)
src/view/DashboardView.tsx   Obsidian tab that mounts React
src/ui/                      React components
scripts/make_sample_vault.py fake vault generator (standard library only)
eslint.config.js             lint rules + read-only/no-network guard
esbuild.config.mjs           build (same setup as Obsidian's sample plugin)
```
The v1 Windows app (FastAPI + pywebview `.exe`) is retired; its code is at tag `v0.0.1`.
