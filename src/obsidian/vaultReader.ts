import { debounce, TFile } from "obsidian";
import type { App, EventRef, TAbstractFile } from "obsidian";
import type { NoteSource } from "../core/noteSource";

/** Quiet period before a burst of vault events triggers one refresh. */
const REFRESH_DELAY_MS = 250;

/**
 * The only module that touches the vault (plan v2 §4).
 *
 * Read-only: it lists notes and listens to vault events. It never writes,
 * renames or deletes anything; `npm run lint` enforces that for all of `src/`.
 */
export class VaultReader implements NoteSource {
  /** @param app Obsidian's app object, from the plugin. */
  constructor(private readonly app: App) {}

  /** Number of Markdown notes in the vault right now. */
  countNotes(): number {
    return this.app.vault.getMarkdownFiles().length;
  }

  /**
   * Calls `onChange` after notes are created, deleted or renamed.
   *
   * Obsidian fires "create" once per file while a vault loads, so calls are
   * debounced: a burst of events gives one refresh.
   */
  watchNotes(onChange: () => void): () => void {
    const vault = this.app.vault;
    const refresh = debounce(onChange, REFRESH_DELAY_MS, true);
    const isNote = (file: TAbstractFile): boolean => file instanceof TFile && file.extension === "md";

    const refs: EventRef[] = [
      vault.on("create", (file) => {
        if (isNote(file)) refresh();
      }),
      vault.on("delete", (file) => {
        if (isNote(file)) refresh();
      }),
      vault.on("rename", (file, oldPath) => {
        if (isNote(file) || oldPath.endsWith(".md")) refresh();
      }),
    ];

    return () => {
      refresh.cancel();
      refs.forEach((ref) => vault.offref(ref));
    };
  }
}
