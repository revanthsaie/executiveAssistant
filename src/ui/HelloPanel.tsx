import { useEffect, useState } from "react";
import type { NoteSource } from "../core/noteSource";

/** Props for {@link HelloPanel}. */
interface HelloPanelProps {
  /** Where the note count comes from (the vault, or a fake in tests). */
  notes: NoteSource;
}

/**
 * M0 "hello" screen: proves the plugin loads, React renders inside Obsidian,
 * and the vault can be read. Shows a live note count.
 */
export function HelloPanel({ notes }: HelloPanelProps) {
  const [count, setCount] = useState(() => notes.countNotes());

  useEffect(() => {
    // Re-read once on subscribe: notes may have changed since the first render.
    setCount(notes.countNotes());
    return notes.watchNotes(() => setCount(notes.countNotes()));
  }, [notes]);

  return (
    <div className="ea-hello">
      <h2>Executive Assistant</h2>
      <p className="ea-count">
        <span className="ea-count-number">{count.toLocaleString()}</span>
        {count === 1 ? " note" : " notes"} in this vault
      </p>
      <p className="ea-muted">Read-only. M0 test build: the task dashboard arrives in M1.</p>
    </div>
  );
}
