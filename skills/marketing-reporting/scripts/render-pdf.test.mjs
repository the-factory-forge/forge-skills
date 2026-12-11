import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { mkdtemp, readFile, rm, writeFile } from "node:fs/promises";
import os from "node:os";
import path from "node:path";
import { test } from "node:test";
import { fileURLToPath } from "node:url";

const renderer = fileURLToPath(new URL("render-pdf.mjs", import.meta.url));

test("renders Markdown beside its source and preserves a previous PDF on rejected input", async t => {
  const directory = await mkdtemp(path.join(os.tmpdir(), "report-render-"));
  t.after(() => rm(directory, { recursive: true, force: true }));
  const input = path.join(directory, "period.md");
  const output = path.join(directory, "period.pdf");
  const render = () => spawnSync(process.execPath, [renderer, input], { encoding: "utf8" });

  const source = "# Synthèse\n\n| Mesure | Valeur |\n| --- | ---: |\n| Visites | **84** |\n\nHuit visites ont suivi une annonce.\n";
  await writeFile(input, source);
  const result = render();
  assert.equal(result.status, 0, result.stderr);
  const bytes = await readFile(output);
  assert.equal(bytes.subarray(0, 5).toString(), "%PDF-");
  assert.equal(await readFile(input, "utf8"), source);

  await writeFile(input, "![External image](https://example.invalid/report.png)");
  const rejected = render();
  assert.equal(rejected.status, 1);
  assert.match(rejected.stderr, /embedded images/);
  assert.deepEqual(await readFile(output), bytes);
});
