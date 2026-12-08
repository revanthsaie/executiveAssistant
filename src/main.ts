import { Plugin } from "obsidian";
import type { WorkspaceLeaf } from "obsidian";
import { VaultReader } from "./obsidian/vaultReader";
import { DASHBOARD_ICON, DashboardView, VIEW_TYPE_DASHBOARD } from "./view/DashboardView";

/**
 * Plugin entry point. Registers the dashboard view, a ribbon icon and a
 * command that open it. Everything stays read-only (plan v2 §6).
 */
export default class ExecutiveAssistantPlugin extends Plugin {
  /** Called by Obsidian when the plugin is enabled. */
  async onload(): Promise<void> {
    const reader = new VaultReader(this.app);
    this.registerView(VIEW_TYPE_DASHBOARD, (leaf) => new DashboardView(leaf, reader));

    this.addRibbonIcon(DASHBOARD_ICON, "Open Executive Assistant", () => {
      void this.activateView();
    });
    this.addCommand({
      id: "open-dashboard",
      name: "Open dashboard",
      callback: () => {
        void this.activateView();
      },
    });
  }

  /** Focuses the dashboard if it is open, otherwise opens it in a new tab. */
  async activateView(): Promise<void> {
    const { workspace } = this.app;
    let leaf: WorkspaceLeaf | undefined = workspace.getLeavesOfType(VIEW_TYPE_DASHBOARD)[0];
    if (!leaf) {
      leaf = workspace.getLeaf("tab");
      await leaf.setViewState({ type: VIEW_TYPE_DASHBOARD, active: true });
    }
    await workspace.revealLeaf(leaf);
  }
}
