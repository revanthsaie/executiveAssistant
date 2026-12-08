# Executive Assistant — Plan v2 (Obsidian plugin)

> Status: **APPROVED v2** (drafted 2026-11-29, dates moved and approved 2026-12-09, D1–D5 as recommended in §8).
> Replaces v1 (Windows app, approved 2026-11-26), which you can still read at tag [`v0.0.1`](https://github.com/revanthsaie/executiveAssistant/blob/v0.0.1/docs/plan.md).
> Mode: **builder** (Claude writes the code; retrieval design explained as we go)

---

## 0. What changed and why

The work laptop doesn't allow v1's unsigned `.exe` (tested 2026-11-29). Obsidian is already on that laptop and runs plugins, so v2 delivers the same product as **our own Obsidian plugin**.

```mermaid
flowchart LR
    G["Same goal:<br/>tasks at a glance, find notes, daily briefing"]
    G --> V1["v1: Windows app<br/>unsigned .exe in an 18.6 MB zip"] --> X["Blocked by IT"]
    G --> V2["v2: Obsidian plugin<br/>three text files"] --> Q["Needs IT's yes,<br/>but no .exe and no installer"]
```

| | v1: Windows app | v2: Obsidian plugin |
|---|---|---|
| Runs in | Its own window (pywebview) | A view inside Obsidian |
| Reads the vault | Our own file scanner | Obsidian's API |
| Watching files, opening notes, saving settings | We build it | Obsidian provides it |
| Index | SQLite file | In memory (M1), IndexedDB when needed (M3) |
| Language | Python + TypeScript | TypeScript |
| **Kept from v1** | – | Goal, read-only rule, tasks parsed without AI, React UI, local AI first, Haiku opt-in, milestones M1–M4 |

**What it costs:** the data and AI logic moves from Python, where you are strongest, to TypeScript, so you will maintain less of it yourself. It is not a restart: what we drop is a hello window, about 140 lines of Python (§10).

## 1. Goal

An **Obsidian plugin** for the work laptop that sits on your vault and:

1. Shows **every task at a single glance** in a clean dashboard, without you hunting through dated folders.
2. Lets you **find the right note** fast: keyword search first, then "ask a question, get an answer with links to the notes".
3. Gives you a **daily briefing**: what's open, what's getting old, and what you wrote yesterday.

**Done for v1.0 (portfolio-ready):** you use it every working day for a week without opening the vault folders by hand to find tasks or notes. *(Unchanged from v1.)*

## 2. Facts this plan is built on (from you)

| Topic | Answer | Date |
|---|---|---|
| Purpose | A tool for your day job, not side income and not a learning project | 26 Nov |
| Vault | Obsidian, on the Windows work laptop, many folders and growing | 26 Nov |
| Status marks | `[ ]` = open or in progress, `[X]` = done | 26 Nov |
| Task lines | `[ ] task`, **without a dash** in front | 29 Nov |
| Where tasks are | Mostly in `YYYY-MM-DD` folders, some in other notes | 29 Nov |
| Inside a date folder | Notes **and** subfolders | 29 Nov |
| Community plugins on the work laptop | Unknown, checked in M0 | 29 Nov |
| Unsigned `.exe` on the work laptop | Not allowed | 29 Nov |
| AI | Local first. Enterprise Claude Haiku as an optional fallback | 26 Nov |
| Laptop | 16 GB RAM, no GPU | 26 Nov |
| Repo | Public | 26 Nov |
| secondBrain | Paused while this project runs | 26 Nov |

**Consequence of the task format:** Obsidian's API recognises a task only when it is a list item ([`ListItemCache.task`, API 1.14.4](https://github.com/obsidianmd/obsidian-api/blob/master/obsidian.d.ts)). `[ ] task` without a dash is plain text to Obsidian, so its own task search can't see yours and the plugin needs its **own line parser**. The parser also reads `- [ ] task`, so you can switch to that form at any time.

## 3. Scope

**In scope (v1.0)**
- A dashboard view that opens from a ribbon icon or the command palette.
- Read-only scan of all `.md` notes in the vault.
- Open tasks grouped by date folder, oldest first. A task's date is the nearest `YYYY-MM-DD` folder above its note. Notes with no such folder go in a "No date" group at the end; dates are never guessed from file timestamps.
- Counts of open and done tasks; filter by text or folder; click a task to open its note at that line.
- Auto-refresh when notes change.
- Ranked keyword search with highlighted snippets (M2).
- "Ask my vault": local answers with links to the source notes, plus a per-question **"Use Haiku"** toggle (M3).
- Daily briefing view (M4).

**Out of scope (v1.0) → `BACKLOG.md`**
- Writing to notes (ticking tasks done). The plugin stays **read-only**.
- Publishing to Obsidian's community plugin directory.
- Mobile, email and calendar integration, multi-user, sync.

## 4. Architecture

```mermaid
flowchart LR
    subgraph L["Work laptop, inside Obsidian"]
        V[("Vault<br/>.md notes")]
        subgraph P["Plugin: main.js"]
            R["vaultReader<br/>list · read · watch · open<br/>(the only code that touches the vault)"]
            T["taskParser<br/>pure functions"]
            I["taskIndex<br/>group · count · filter"]
            UI["Dashboard view<br/>React"]
            S["Search index (M2)"]
            A["Ask my vault (M3)"]
        end
        O["Ollama (M3, if IT allows it)"]
    end
    H["Claude Haiku (M3, opt-in per question)"]

    V -- read only --> R --> T --> I --> UI
    R -- note changed --> T
    UI -- open note at line --> R
    R --> S --> A
    A -- "127.0.0.1 only" --> O
    A -. "only when you toggle it" .-> H
```

```mermaid
flowchart LR
    Mac["Mac: write code,<br/>test in Obsidian on a fake vault"] -- tag --> CI["GitHub Actions (Linux)<br/>builds the plugin"]
    CI --> REL["GitHub Release<br/>zip: main.js, manifest.json, styles.css"]
    REL -- "after IT's yes" --> Win["Work laptop:<br/>unzip into .obsidian/plugins"]
```

**How it works**
- A plugin is `main.js` + `manifest.json` (+ `styles.css`) in the vault's `.obsidian/plugins/<id>` folder. [Build a plugin](https://docs.obsidian.md/Plugins/Getting+started/Build+a+plugin), [release guide](https://docs.obsidian.md/Plugins/Releasing/Release+your+plugin+with+GitHub+Actions)
- React mounts inside Obsidian's `ItemView`, as the official guide shows. [React guide](https://docs.obsidian.md/Plugins/Getting+started/Use+React+in+your+plugin)
- Notes are listed with `getMarkdownFiles()` and read with `cachedRead()`, which is meant for content you only display. [Vault guide](https://docs.obsidian.md/Plugins/Vault)
- `metadataCache.on('changed')` hands over the changed note **with its text**, so a refresh needs no extra read. It doesn't fire on renames, so renames and deletes use vault events. [API reference](https://docs.obsidian.md/Reference/TypeScript+API/MetadataCache/on('changed'))
- Opening a note at an exact line uses `openLinkText` with `eState: { line }`. The `line` key is undocumented, so it's **NOT VERIFIED**; M1 tests it and falls back to the Editor API.

**Key design idea (unchanged):** tasks need **no AI**. A status mark plus a folder date is structured data, so a deterministic parser handles it.

**Parser rules**

| Line in a note | Result |
|---|---|
| `[ ] call the vendor` | open |
| `[X] send the report` or `[x] …` | done |
| `- [ ] …`, `* [ ] …`, `1. [ ] …`, indented lines | same as above |
| `[/] …` or any other single mark | "unknown status": shown in a diagnostics count, never dropped silently |
| `[X](https://…)`, `[[Note]]` | ignored, these are links |
| `text with [ ] in the middle` | ignored |
| anything inside a fenced code block | ignored |

**Modules**

| File | Job | Uses Obsidian's API |
|---|---|---|
| `src/main.ts` | Registers the view, ribbon icon and command | yes |
| `src/obsidian/vaultReader.ts` | List, read, watch, open. The only file that touches the vault | yes, read-only |
| `src/core/taskParser.ts` | Text → tasks | no |
| `src/core/taskIndex.ts` | Keep, group, count and filter tasks | no |
| `src/view/DashboardView.tsx` | Obsidian view that mounts React | yes |
| `src/ui/` | React components | no |

`core/` and `ui/` don't import Obsidian, so they could move to another host later without a rewrite.

## 5. Tech choices and trade-offs

### 5.1 D1: build tool — **your decision**

| Option | For | Against |
|---|---|---|
| **A. esbuild** (recommended) | It's the official template, so every Obsidian doc applies as written. [Sample plugin](https://github.com/obsidianmd/obsidian-sample-plugin) | One new tool in the repo |
| B. Vite 8 library mode | Already in the repo | Must be bent into a single CommonJS file with Obsidian marked external; no official plugin guide uses it. [Vite library mode](https://vite.dev/guide/build#library-mode) |

### 5.2 D2: styling — **your decision**

| Option | For | Against |
|---|---|---|
| **A. Plain CSS with Obsidian's variables** (recommended) | Follows your theme and dark mode, and is what the guidelines ask for. [Plugin guidelines](https://docs.obsidian.md/Plugins/Releasing/Plugin+guidelines) | More CSS written by hand (by me) |
| B. Tailwind 4 with a prefix and no Preflight | Faster styling. [Tailwind Preflight](https://tailwindcss.com/docs/preflight) | Tailwind puts its classes in a cascade layer, and un-layered styles always beat layered ones ([MDN](https://developer.mozilla.org/en-US/docs/Web/CSS/@layer)). Wherever Obsidian styles an element, Tailwind could lose (**NOT VERIFIED** in Obsidian) |

### 5.3 D3: is M2 still worth it? — **your decision**

Obsidian already has keyword search with path, line and task operators and result context ([Search](https://obsidian.md/help/plugins/search)). Rebuilding that would waste your time.

| Option | For | Against |
|---|---|---|
| **A. Keep M2, but only as a ranked index** (recommended) | M3's "ask my vault" needs a ranked index anyway. [MiniSearch](https://github.com/lucaong/minisearch) is in-memory, has no dependencies, and does prefix and fuzzy matching | Some overlap with Obsidian's search |
| B. Drop M2, go straight to M3 | Saves about two weeks | M3 becomes the riskiest milestone with no search to fall back on |

### 5.4 Local AI (M3, mostly unchanged)

| Piece | Choice | Why |
|---|---|---|
| Runtime | **Ollama**, if IT allows it | [Ollama Windows docs](https://docs.ollama.com/windows) |
| Answer model | `qwen3:4b` or `llama3.2:3b`, picked by a quality test in M3 | Sizes from a third-party guide. [aiweekly guide](https://aiweekly.co/learning-ai/generative-ai/how-to-run-llms-locally-with-ollama) |
| Embeddings | `nomic-embed-text` via `/api/embed`, vectors kept in IndexedDB outside the vault folder | Same guide; storage design **NOT VERIFIED** |
| Retrieval | Keyword (M2 index) + semantic, best chunks of both go to the model, which must cite them | Hybrid search, as in v1 |
| Connection | Streaming `fetch`. Ollama accepts `app://*` origins by default ([source](https://github.com/ollama/ollama/blob/main/envconfig/config.go)). That Obsidian's origin is `app://obsidian.md` is **NOT VERIFIED**; M3 tests it. Fallback: Obsidian's `requestUrl`, which has no CORS limits ([docs](https://docs.obsidian.md/Reference/TypeScript+API/requestUrl)) but can't stream (**NOT VERIFIED**) | Streaming matters because CPU answers are slow |
| Fallback model | Claude Haiku, **off by default**, toggled per question | Better answers when the local one is weak |

**Be realistic (unchanged):** CPU-only generation is slow. One source puts a 7B model at about 8 tokens/sec on an i7. [learnAI ch.5](https://kshirol-dev.github.io/learnAI/SmallModelsLocalAI/05-ollama.html) A 3–4B model will be faster, but expect several seconds per answer.

### 5.5 Build cost
Standard GitHub-hosted runners are free for public repos, and v2 needs only a Linux runner. [GitHub Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions)

## 6. Data safety and IT

**The gate: nothing is installed on the work laptop until IT says yes in writing.** Building and testing on the Mac with fake notes needs nobody's permission.

What IT should know, and what we do about it:

| Fact | What we do |
|---|---|
| Obsidian can't restrict a plugin: it gets the same access as Obsidian, and community plugins can read files and use the internet ([Plugin security](https://obsidian.md/help/plugin-security)) | One module reads the vault, and nothing writes to notes. A lint check bans every write call, and every network call until M3 |
| Plugins that aren't in the official directory aren't reviewed by Obsidian ([Teams security](https://obsidian.md/help/teams/security)) | Source is public and readable. Each release zip gets a build attestation that ties it to its commit ([GitHub](https://docs.github.com/en/actions/concepts/security/artifact-attestations)) |
| Restricted mode is on by default and must be off for any community plugin ([Plugin security](https://obsidian.md/help/plugin-security)) | Asked in the IT request; checked in M0 |
| Obsidian is free for commercial use ([Licence](https://obsidian.md/license)) | Nothing to buy |

Rules for the code:
- The repo contains **no real notes, ever**. Development uses a generated fake vault.
- The plugin never writes to notes. It saves only its own settings, in its own `data.json`.
- M0–M2 contain **no network code at all**. M3 talks to Ollama on `127.0.0.1`, and to Haiku only for a question where you tick the toggle; the UI shows which snippets will be sent.
- API key: not in `data.json`, which is plaintext inside the vault folder. Obsidian's `SecretStorage` (since 1.11.4) keeps secrets in local storage keyed to the vault; encryption isn't documented, so we decide in M3. [Secret storage guide](https://docs.obsidian.md/plugins/guides/secret-storage)

## 7. Milestones

Time budget: 1–2 h weekday evenings, ~3 h/day at weekends. Each task is 30–60 min.

| # | Milestone | Done when | Target |
|---|---|---|---|
| **M0** | **De-risk spike** | A "hello" view opens in Obsidian **on the work laptop** and shows the note count. Ollama runs one prompt there, or IT has said no to it | **Sun 2026-12-20** (was 30 Nov, then 6 Dec) |
| **M1** | **Task dashboard** | Every open task listed by date folder, oldest first, with counts, filters, click-to-open at the line, auto-refresh. Works on the real vault. First scan of 2,000 fake notes in under 2 s on the Mac | **Sun 2026-12-27** |
| **M2** | **Keyword search** | Type words → ranked notes with highlighted snippets in < 0.5 s; filter by folder or date | **Sun 2027-01-10** (holiday buffer) |
| **M3** | **Ask my vault** | Ask a question → local answer with clickable links to notes; Haiku toggle works; model picked by a small test set | **Sun 2027-01-31** |
| **M4** | **Daily briefing → v1.0** | Morning view: open tasks, tasks open > N days, yesterday's notes. One week of daily use | **Sun 2027-02-14** |

All dates moved two weeks on 2026-12-09: 6 Dec passed with plan v2 still unapproved. The gaps between milestones are unchanged; M1 stays one week after M0 because Obsidian already provides file reading, change events and opening notes, which v1 had to build. If IT hasn't answered by 20 Dec, M0 stays open and you decide whether M1 coding starts on the Mac meanwhile.

### M0 task breakdown

| # | Task | Who | Time |
|---|---|---|---|
| 1 | Approve this plan (D1–D5 in §8) | You | 10 min |
| 2 | Send the IT request. On the laptop, note the Community plugins state and the Obsidian version | You | 10 min |
| 3 | Install Obsidian on the Mac (not installed today) | You | 10 min |
| 4 | Fake vault generator, `scripts/make_sample_vault.py`, matching §2 | Claude | 30–60 min |
| 5 | Plugin skeleton: manifest, build, React hello view with the note count | Claude | 30–60 min |
| 6 | Load it in Obsidian on the Mac and check it | Both | 30 min |
| 7 | Lint check: no write calls, no network calls | Claude | 30 min |
| 8 | Retire the `.exe` code (§10); update README, `environment.yml`, `.gitignore` | Claude | 30–60 min |
| 9 | Release workflow: zip of the three files + attestation; release `v0.0.2` | Claude | 30–60 min |
| 10 | **After IT's yes:** install on the laptop, open the view, run one Ollama prompt if allowed | You | 30 min |

## 8. Decisions and open questions

**Decided 2026-12-09** (all as recommended)

| # | Decision | Choice |
|---|---|---|
| D1 | Build tool | esbuild |
| D2 | Styling | Plain CSS with Obsidian's variables |
| D3 | M2 | Keep, as the ranked index M3 needs |
| D4 | `.exe` code | Remove from `develop`; it stays at tag `v0.0.1` (§10) |
| D5 | Dates | M0 → Sun 20 Dec 2026, then M1 27 Dec, M2 10 Jan, M3 31 Jan, M4 14 Feb (§7) |

**Open**
1. **IT:** may a self-written plugin run in Obsidian on the laptop? May community plugins be turned on? Is Ollama allowed? May note excerpts go to the enterprise Claude account? (All in the IT request.)
2. **Community plugins state and Obsidian version** on the laptop (M0 task 2). The version sets `minAppVersion` in the manifest; for now it is `0.16.0`, the newest `@since` among the APIs the skeleton uses (obsidian.d.ts 1.16.0).
3. **Enterprise Claude access:** a direct API key or a company gateway URL? (Needed by M3.)
4. **Where the vault folder is synced, if at all** (OneDrive, Git, none). It decides where M3's index may live. (Needed by M3.)

Answered: folder structure and task format (29 Nov, §2); public repo (26 Nov).

## 9. Risks

| Risk | Mitigation |
|---|---|
| IT says no to a self-written plugin | No-code fallback: write tasks as `- [ ] task`. Obsidian's own `task-todo:` search then finds open tasks, and a `query` block keeps that search in a note ([Search](https://obsidian.md/help/plugins/search)). The plugin would still work in a personal vault |
| Community plugins can't be turned on, or `.obsidian` isn't writable | M0 finds out first (tasks 2 and 10) |
| A plugin bug slows Obsidian down | Scan in small batches after startup; targets in M1; Obsidian can disable the plugin in Settings |
| Local answers are poor or slow | M2 ships first; Haiku toggle; model test set in M3 |
| Notes vary more than expected | Parser rules in §4, fake vault that covers them, unknown marks counted instead of dropped |
| Obsidian or API changes | Pin `minAppVersion`; the sample plugin and API types are versioned |
| Losing interest mid-way | Each milestone ships something you use daily; M1 alone solves "can't track tasks" |

## 10. What happens to the Windows app's code (D4)

Nothing is deleted until you approve D4. Everything stays readable at tag `v0.0.1`.

| Today | v2 |
|---|---|
| `src/executive_assistant/`, `run_app.py`, `executive_assistant.spec`, `pyproject.toml` | Removed from `develop` |
| `frontend/` | Removed. Its only screen is a hello page; React stays as the UI library |
| `.github/workflows/build-windows.yml` | Replaced by a plugin release workflow |
| `environment.yml` | Keeps Python, Node and `gh`; drops FastAPI, uvicorn, pywebview and PyInstaller |
| Git tags | Keep `v0.1.0` style. Obsidian's directory wants tags equal to the manifest version ([release guide](https://docs.obsidian.md/Plugins/Releasing/Release+your+plugin+with+GitHub+Actions)), so that only changes if we ever publish there |
| Plugin id | `executive-assistant` (lowercase and hyphens, can't contain "obsidian" or end in "plugin"). [Manifest](https://docs.obsidian.md/Reference/Manifest) |
