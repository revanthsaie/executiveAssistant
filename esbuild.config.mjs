// Builds the plugin into a single CommonJS main.js, as Obsidian expects.
// Follows the official sample plugin's esbuild setup:
// https://github.com/obsidianmd/obsidian-sample-plugin
//
//   node esbuild.config.mjs             dev: watch, write into the fake vault
//   node esbuild.config.mjs production  release: minified, write into build/
import esbuild from "esbuild";
import { existsSync } from "node:fs";
import { copyFile, mkdir } from "node:fs/promises";
import { builtinModules } from "node:module";
import path from "node:path";

const prod = process.argv[2] === "production";
const FAKE_VAULT = "sample_vault";
const outdir = prod ? "build" : path.join(FAKE_VAULT, ".obsidian", "plugins", "executive-assistant");

if (!prod && !existsSync(path.join(FAKE_VAULT, ".fake-vault.json"))) {
  console.error(`No fake vault in ${FAKE_VAULT}/. Run "npm run vault" first.`);
  process.exit(1);
}

/** Copies manifest.json and styles.css next to main.js after each good build. */
const copyStatic = {
  name: "copy-static",
  setup(build) {
    build.onEnd(async (result) => {
      if (result.errors.length > 0) return;
      await mkdir(outdir, { recursive: true });
      for (const file of ["manifest.json", "styles.css"]) {
        await copyFile(file, path.join(outdir, file));
      }
    });
  },
};

const context = await esbuild.context({
  entryPoints: ["src/main.ts"],
  bundle: true,
  // Provided by Obsidian at runtime, never bundled.
  external: [
    "obsidian",
    "electron",
    "@codemirror/*",
    "@lezer/*",
    ...builtinModules,
    ...builtinModules.map((m) => `node:${m}`),
  ],
  format: "cjs",
  target: "es2020",
  jsx: "automatic",
  define: { "process.env.NODE_ENV": JSON.stringify(prod ? "production" : "development") },
  logLevel: "info",
  sourcemap: prod ? false : "inline",
  minify: prod,
  treeShaking: true,
  outfile: path.join(outdir, "main.js"),
  plugins: [copyStatic],
});

if (prod) {
  await context.rebuild();
  await context.dispose();
} else {
  await context.watch();
  console.log(`Watching. Output: ${outdir}/ (reload the plugin in Obsidian to see changes)`);
}
