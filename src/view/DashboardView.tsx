import { ItemView } from "obsidian";
import type { WorkspaceLeaf } from "obsidian";
import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import type { Root } from "react-dom/client";
import type { NoteSource } from "../core/noteSource";
import { HelloPanel } from "../ui/HelloPanel";

/** Obsidian's id for this view type. */
export const VIEW_TYPE_DASHBOARD = "executive-assistant-dashboard";

/** Icon name from Obsidian's Lucide set, used for the tab and the ribbon. */
export const DASHBOARD_ICON = "list-checks";

/**
 * The plugin's tab. Mounts React on open and unmounts it on close, as in
 * Obsidian's React guide:
 * https://docs.obsidian.md/Plugins/Getting+started/Use+React+in+your+plugin
 */
export class DashboardView extends ItemView {
  private root: Root | null = null;

  /**
   * @param leaf  The workspace leaf (tab) that hosts this view.
   * @param notes Read-only access to the vault's notes.
   */
  constructor(leaf: WorkspaceLeaf, private readonly notes: NoteSource) {
    super(leaf);
  }

  /** Obsidian's id for this view type. */
  getViewType(): string {
    return VIEW_TYPE_DASHBOARD;
  }

  /** Title shown on the tab. */
  getDisplayText(): string {
    return "Executive Assistant";
  }

  /** Icon shown on the tab. */
  getIcon(): string {
    return DASHBOARD_ICON;
  }

  /** Mounts the React UI into the view's content area. */
  async onOpen(): Promise<void> {
    this.root = createRoot(this.contentEl);
    this.root.render(
      <StrictMode>
        <HelloPanel notes={this.notes} />
      </StrictMode>,
    );
  }

  /** Unmounts React so its listeners are released with the tab. */
  async onClose(): Promise<void> {
    this.root?.unmount();
    this.root = null;
  }
}
