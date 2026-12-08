"""Generate a fake Obsidian vault for developing and testing the plugin.

The vault mimics the real one's *shape* (plan v2 §2) with made-up text:

- ``YYYY-MM-DD`` date folders holding notes **and** subfolders, mostly at the
  vault root and a few nested under ``Meetings/`` (so "nearest date folder
  above the note" is exercised).
- Notes outside any date folder (``Projects/``, ``People/``, ``Reference/``,
  ``Inbox.md``): their tasks belong in the "No date" group.
- Task lines in every form the parser must handle (plan v2 §4, parser rules):
  ``[ ] task`` without a dash (the main form), ``[X]``/``[x]`` done, list
  prefixes (``-``, ``*``, ``1.``), indented lines, and unknown marks such as
  ``[/]``.
- Look-alikes the parser must ignore: ``[X](https://...)`` links, ``[[Note]]``
  wiki-links, ``[ ]`` in the middle of a sentence, and task-like lines inside
  fenced code blocks.

Next to the notes it writes ``.fake-vault.json``: the seed, the options and the
**expected** task counts per date group. The M1 parser is checked against it.
The file also marks the folder as generated, so the script never overwrites a
folder it did not create (it refuses to touch a real vault).

Usage::

    python scripts/make_sample_vault.py                  # 2,000 notes in sample_vault/
    python scripts/make_sample_vault.py --notes 200 --seed 7 --end-date 2026-12-04

Standard library only; no network, no real data.
"""

from __future__ import annotations

import argparse
import json
import random
import shutil
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import date, timedelta
from pathlib import Path

MARKER_NAME = ".fake-vault.json"
PLUGIN_ID = "executive-assistant"
NO_DATE = "No date"

# ---------------------------------------------------------------------------
# Fake vocabulary: generic office words only. Nothing from a real workplace.
# ---------------------------------------------------------------------------
VERBS = [
    "Call", "Email", "Review", "Send", "Draft", "Update", "Book", "Check",
    "Follow up on", "Prepare", "Share", "Fix", "Plan", "Ask about", "Approve",
]
OBJECTS = [
    "the vendor quote", "the quarterly report", "the budget draft",
    "the onboarding checklist", "the team offsite agenda", "the slide deck",
    "the data pipeline runbook", "the access request", "the meeting notes",
    "the training plan", "the risk register", "the café booking",
    "the dashboard metrics", "the contract renewal", "the release notes",
]
PEOPLE = ["Alex", "Sam", "Jordan", "Taylor", "Casey", "Morgan", "Riley", "Jamie"]
PROJECTS = ["Apollo", "Birch", "Comet", "Delta Lake POC", "Echo", "Falcon"]
TOPICS = [
    "standup", "1-1", "planning", "retro", "design review", "vendor sync",
    "budget", "hiring", "incident review", "roadmap",
]
SENTENCES = [
    "Discussed the timeline and agreed to revisit next week.",
    "Most items are on track; two need an owner.",
    "Numbers look fine, but the source table is late on Mondays.",
    "Decision: keep the current approach until the pilot ends.",
    "Open question about who signs off on the final version.",
    "Notes are rough; tidy them before sharing.",
]
UNKNOWN_MARKS = ["/", "-", "?", ">", "!"]


@dataclass
class Expected:
    """Expected parser output for the generated vault (the ground truth)."""

    by_group: dict[str, Counter] = field(default_factory=lambda: defaultdict(Counter))
    ignored_lookalikes: int = 0

    def add(self, group: str, kind: str) -> None:
        """Count one task line of ``kind`` (open/done/unknown) in ``group``."""
        self.by_group[group][kind] += 1

    def as_dict(self) -> dict:
        """Return a JSON-ready dict with totals and per-group counts."""
        totals: Counter = Counter()
        for counts in self.by_group.values():
            totals.update(counts)
        groups = {
            g: {k: self.by_group[g].get(k, 0) for k in ("open", "done", "unknown")}
            for g in sorted(self.by_group, key=lambda g: (g == NO_DATE, g))
        }
        return {
            "totals": {k: totals.get(k, 0) for k in ("open", "done", "unknown")},
            "ignored_lookalikes": self.ignored_lookalikes,
            "groups": groups,
        }


class NoteWriter:
    """Builds the text of one note and records the expected task counts."""

    def __init__(self, rng: random.Random, group: str, expected: Expected) -> None:
        """Start an empty note whose tasks count towards ``group``."""
        self.rng = rng
        self.group = group
        self.expected = expected
        self.lines: list[str] = []

    def task_text(self) -> str:
        """Return a random fake task description."""
        text = f"{self.rng.choice(VERBS)} {self.rng.choice(OBJECTS)}"
        if self.rng.random() < 0.3:
            text += f" with {self.rng.choice(PEOPLE)}"
        return text

    def add_task(self) -> None:
        """Add one task line in a random form and record what it should parse to."""
        roll = self.rng.random()
        if roll < 0.55:
            kind, mark = "open", " "
        elif roll < 0.93:
            kind, mark = "done", self.rng.choice(["X", "X", "x"])
        else:
            kind, mark = "unknown", self.rng.choice(UNKNOWN_MARKS)

        form = self.rng.random()
        if form < 0.70:
            prefix = ""                                    # main form: "[ ] task"
        elif form < 0.80:
            prefix = "- "
        elif form < 0.85:
            prefix = "* "
        elif form < 0.90:
            prefix = f"{self.rng.randint(1, 9)}. "
        else:
            prefix = self.rng.choice(["    ", "\t", "  - "])  # indented / sub-task
        self.lines.append(f"{prefix}[{mark}] {self.task_text()}")
        self.expected.add(self.group, kind)

    def add_lookalike(self) -> None:
        """Add a line that looks like a task but must be ignored."""
        choice = self.rng.randrange(4)
        if choice == 0:
            self.lines.append(f"[X](https://example.com/{self.rng.randint(1, 999)}) see the link")
        elif choice == 1:
            self.lines.append(f"[[{self.rng.choice(PROJECTS)}]] has the background.")
        elif choice == 2:
            self.lines.append("Mark items with [ ] in the middle of a sentence to track them.")
        else:
            self.lines += ["```text", "[ ] not a task, inside a code block", "[X] also not a task", "```"]
        self.expected.ignored_lookalikes += 1

    def add_prose(self) -> None:
        """Add a heading, a sentence or a blank line."""
        roll = self.rng.random()
        if roll < 0.2:
            self.lines.append(f"## {self.rng.choice(TOPICS).title()}")
        elif roll < 0.8:
            self.lines.append(self.rng.choice(SENTENCES))
        else:
            self.lines.append("")

    def build(self, title: str, n_lines: int, task_share: float) -> str:
        """Fill the note with ``n_lines`` mixed lines and return its text."""
        self.lines = [f"# {title}", ""]
        for _ in range(n_lines):
            r = self.rng.random()
            if r < task_share:
                self.add_task()
            elif r < task_share + 0.05:
                self.add_lookalike()
            else:
                self.add_prose()
        return "\n".join(self.lines) + "\n"


def working_days(end: date, count: int) -> list[date]:
    """Return ``count`` weekdays ending on or before ``end``, oldest first."""
    days: list[date] = []
    d = end
    while len(days) < count:
        if d.weekday() < 5:
            days.append(d)
        d -= timedelta(days=1)
    return sorted(days)


def check_target(out: Path) -> None:
    """Refuse to write into a folder that exists, isn't empty and isn't ours.

    A generated vault has ``.fake-vault.json`` at its root. Anything else
    could be a real vault, so the script stops instead of overwriting it.
    """
    if not out.exists():
        return
    if not out.is_dir():
        sys.exit(f"Refusing: {out} exists and is not a folder.")
    entries = [p for p in out.iterdir() if p.name != ".gitkeep"]
    if entries and not (out / MARKER_NAME).is_file():
        sys.exit(
            f"Refusing: {out} is not empty and has no {MARKER_NAME}, "
            "so it may be a real vault. Pick an empty folder."
        )


def clear_generated(out: Path) -> None:
    """Delete the notes of a previously generated vault, keeping dot-entries.

    ``.obsidian/`` (Obsidian's settings and the dev build of the plugin) and
    ``.gitkeep`` survive; the old marker is replaced at the end.
    """
    for p in out.iterdir():
        if p.name.startswith("."):
            continue
        if p.is_dir():
            shutil.rmtree(p)
        else:
            p.unlink()


def write_note(out: Path, rel: str, text: str) -> None:
    """Write one note at ``out/rel``, creating parent folders."""
    path = out / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def enable_plugin(out: Path) -> None:
    """List the plugin in ``.obsidian/community-plugins.json`` if not there yet.

    Obsidian still asks you to turn off Restricted mode before it loads it.
    """
    cfg = out / ".obsidian" / "community-plugins.json"
    cfg.parent.mkdir(parents=True, exist_ok=True)
    enabled = json.loads(cfg.read_text(encoding="utf-8")) if cfg.is_file() else []
    if PLUGIN_ID not in enabled:
        enabled.append(PLUGIN_ID)
        cfg.write_text(json.dumps(enabled, indent=2) + "\n", encoding="utf-8")


def generate(out: Path, n_notes: int, seed: int, end: date) -> dict:
    """Generate the vault and return the marker content (options + expected counts)."""
    rng = random.Random(seed)
    expected = Expected()
    n_dated = int(n_notes * 0.75)                      # "mostly date folders"
    n_days = max(1, n_dated // 4)
    days = working_days(end, n_days)
    used: set[str] = set()

    def unique(rel: str) -> str:
        """Append a counter to ``rel`` if that path was already used."""
        base, i = rel, 2
        while rel in used:
            rel = base.replace(".md", f" {i}.md")
            i += 1
        used.add(rel)
        return rel

    # Dated notes: a few nested under Meetings/, the rest at the root.
    for i in range(n_dated):
        day = days[i % len(days)]
        folder = day.isoformat()
        if rng.random() < 0.1:
            folder = f"Meetings/{folder}"
        sub = rng.random()
        if sub < 0.65:
            rel = f"{folder}/{rng.choice(TOPICS).title()}.md"
        elif sub < 0.9:
            rel = f"{folder}/Meetings/{rng.choice(TOPICS).title()} with {rng.choice(PEOPLE)}.md"
        else:
            rel = f"{folder}/Drafts/Ideas/{rng.choice(PROJECTS)} draft.md"
        writer = NoteWriter(rng, day.isoformat(), expected)
        title = Path(rel).stem
        write_note(out, unique(rel), writer.build(title, rng.randint(5, 40), 0.35))

    # Undated notes: tasks here go to the "No date" group.
    for i in range(n_notes - n_dated):
        area = rng.random()
        if area < 0.5:
            rel = f"Projects/{rng.choice(PROJECTS)}/{rng.choice(TOPICS).title()}.md"
        elif area < 0.8:
            rel = f"People/{rng.choice(PEOPLE)}.md"
        elif area < 0.98:
            rel = f"Reference/{rng.choice(TOPICS).title()} notes.md"
        else:
            rel = "Inbox.md"
        writer = NoteWriter(rng, NO_DATE, expected)
        write_note(out, unique(rel), writer.build(Path(rel).stem, rng.randint(3, 30), 0.25))

    return {
        "generator": "scripts/make_sample_vault.py",
        "note": "Fake data. Generated by the script; safe to delete and regenerate.",
        "seed": seed,
        "notes": len(used),
        "end_date": end.isoformat(),
        "expected": expected.as_dict(),
    }


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse command-line options."""
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, default=Path(__file__).resolve().parent.parent / "sample_vault",
                    help="target folder (default: sample_vault/ in the repo)")
    ap.add_argument("--notes", type=int, default=2000, help="number of notes (default 2000)")
    ap.add_argument("--seed", type=int, default=42, help="random seed (default 42)")
    ap.add_argument("--end-date", type=date.fromisoformat, default=date.today(),
                    help="newest date folder, YYYY-MM-DD (default today)")
    args = ap.parse_args(argv)
    if args.notes < 1:
        ap.error("--notes must be at least 1")
    return args


def main(argv: list[str] | None = None) -> None:
    """Entry point: check the target, (re)generate the vault, write the marker."""
    args = parse_args(argv)
    out: Path = args.out.resolve()
    check_target(out)
    out.mkdir(parents=True, exist_ok=True)
    clear_generated(out)
    marker = generate(out, args.notes, args.seed, args.end_date)
    (out / MARKER_NAME).write_text(json.dumps(marker, indent=2) + "\n", encoding="utf-8")
    enable_plugin(out)
    t = marker["expected"]["totals"]
    print(f"Wrote {marker['notes']} notes to {out}")
    print(f"Expected tasks: {t['open']} open, {t['done']} done, {t['unknown']} unknown "
          f"({len(marker['expected']['groups'])} groups incl. '{NO_DATE}')")


if __name__ == "__main__":
    main()
