/**
 * What the UI needs from the vault, without depending on Obsidian.
 *
 * `core/` and `ui/` only see this interface, so they could move to another
 * host later (plan v2 §4). The Obsidian implementation is `VaultReader`.
 */
export interface NoteSource {
  /** Number of Markdown notes in the vault right now. */
  countNotes(): number;

  /**
   * Calls `onChange` (debounced) after notes are created, deleted or renamed.
   * Returns a function that stops watching.
   */
  watchNotes(onChange: () => void): () => void;
}
