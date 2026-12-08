// Lint rules, including the plugin's safety guard (plan v2 §6):
//   1. Read-only: nothing in src/ may write, rename or delete vault files.
//   2. No network: M0–M2 contain no network code at all.
// It is a guard against mistakes, not a sandbox: deliberately obfuscated
// code could get past it. Code review and the public source cover the rest.
//
// Run with: npm run lint
import js from "@eslint/js";
import { defineConfig } from "eslint/config";
import tseslint from "typescript-eslint";

/** The one file allowed to reach the vault (plan v2 §4). */
const VAULT_READER = "src/obsidian/vaultReader.ts";

/** Vault / FileManager / DataAdapter methods that change files. */
const VAULT_WRITE_METHODS = [
  "append", "appendBinary", "copy", "create", "createBinary", "createFolder",
  "createNewNote", "delete", "mkdir", "modify", "modifyBinary", "process",
  "processFrontMatter", "promptForDeletion", "remove", "rename", "renameFile",
  "rmdir", "trash", "trashFile", "trashLocal", "trashSystem", "write", "writeBinary",
];

/** Editor methods that change a note's text. Banned everywhere. */
const EDITOR_WRITE_METHODS = ["replaceRange", "replaceSelection", "setLine", "transaction"];

const READ_ONLY = "Read-only plugin: no writes to the vault (plan v2 §6).";
const NO_NETWORK = "No network code before M3 (plan v2 §6).";

/** Network access through window-like objects, e.g. window.fetch. */
const NETWORK_ON_GLOBALS = ["window", "globalThis", "self", "activeWindow"].flatMap((object) =>
  ["fetch", "XMLHttpRequest", "WebSocket", "EventSource", "require"].map((property) => ({
    object,
    property,
    message: NO_NETWORK,
  })),
);

/** Restricted properties that apply in every file. */
const COMMON_PROPERTIES = [
  ...NETWORK_ON_GLOBALS,
  { object: "navigator", property: "sendBeacon", message: NO_NETWORK },
  { property: "adapter", message: `${READ_ONLY} vault.adapter is raw file-system access.` },
  ...EDITOR_WRITE_METHODS.map((property) => ({ property, message: READ_ONLY })),
];

/** Only reach the vault through VaultReader. */
const VAULT_ACCESS = ["vault", "fileManager"].map((property) => ({
  property,
  message: `Only ${VAULT_READER} may touch the vault (plan v2 §4).`,
}));

export default defineConfig(
  { ignores: ["build/", "node_modules/", "sample_vault/", "*.config.*"] },
  js.configs.recommended,
  tseslint.configs.recommended,
  {
    files: ["src/**/*.{ts,tsx}"],
    rules: {
      "no-restricted-globals": [
        "error",
        ...["fetch", "XMLHttpRequest", "WebSocket", "EventSource", "require"].map((name) => ({
          name,
          message: NO_NETWORK,
        })),
      ],
      "no-restricted-imports": [
        "error",
        {
          paths: [
            {
              name: "obsidian",
              importNames: ["requestUrl", "request"],
              message: NO_NETWORK,
            },
          ],
          // Allow-list: relative files, Obsidian's API and React. Anything
          // else (fs, http, electron, npm packages) needs a plan change first.
          patterns: [
            {
              regex: "^(?!\\.{1,2}/|obsidian$|react$|react/jsx-runtime$|react-dom/client$)",
              message: "Import not on the allow-list in eslint.config.js (read-only, no network).",
            },
          ],
        },
      ],
      "no-restricted-properties": ["error", ...COMMON_PROPERTIES, ...VAULT_ACCESS],
      "no-restricted-syntax": [
        "error",
        { selector: "ImportExpression", message: "No dynamic import(); it bypasses the import allow-list." },
      ],
      "no-eval": "error",
      "no-implied-eval": "error",
      "no-new-func": "error",
    },
  },
  {
    // VaultReader may use app.vault, but none of its write methods.
    files: [VAULT_READER],
    rules: {
      "no-restricted-properties": [
        "error",
        ...COMMON_PROPERTIES,
        { property: "fileManager", message: READ_ONLY },
        ...VAULT_WRITE_METHODS.map((property) => ({ property, message: READ_ONLY })),
      ],
    },
  },
);
