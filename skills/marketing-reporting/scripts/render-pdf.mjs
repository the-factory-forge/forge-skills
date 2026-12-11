import { randomUUID } from "node:crypto";
import { readFile, rename, rm, writeFile } from "node:fs/promises";
import { createRequire } from "node:module";
import path from "node:path";

// The caller can supply dependencies from a site or a temporary tools directory.
const requireFromTools = createRequire(path.resolve("package.json"));
const css = `
  @page { size: A4; margin: 16mm 16mm 20mm; }
  * { box-sizing: border-box; }
  body { margin: 0; color: #252e36; font: 10.5pt/1.45 Arial, sans-serif; }
  h1, h2, h3 { color: #183d63; break-after: avoid; line-height: 1.2; }
  h1 { margin: 0 0 12pt; padding-bottom: 8pt; border-bottom: 2pt solid #3476ab; font-size: 20pt; }
  h2 { margin: 16pt 0 5pt; font-size: 14pt; }
  h3 { margin: 10pt 0 4pt; font-size: 12pt; }
  p { margin: 5pt 0; orphans: 3; widows: 3; }
  ul, ol { padding-left: 18pt; }
  table { width: 100%; border-collapse: collapse; margin: 9pt 0 5pt; }
  thead { display: table-header-group; }
  tr { break-inside: avoid; }
  th, td { border: .5pt solid #bac9d5; padding: 4pt 6pt; text-align: left; }
  th { background: #20476b; color: white; }
  tbody tr:nth-child(even) { background: #f1f6fa; }
  table + p { break-before: avoid; }
  p, li, td { overflow-wrap: break-word; }
  a, code, pre { overflow-wrap: anywhere; }
  pre { white-space: pre-wrap; }
  a { color: #124f7d; }
`;

async function main() {
  const inputs = process.argv.slice(2);
  if (!inputs.length || inputs.some(input => !input.endsWith(".md"))) {
    throw new Error("Usage: node render-pdf.mjs report.md [another.md ...]");
  }
  const MarkdownIt = requireFromTools("markdown-it");
  const { chromium } = requireFromTools("playwright");
  const markdown = new MarkdownIt({ html: false });
  markdown.renderer.rules.image = () => {
    throw new Error("This renderer supports text reports. Remove embedded images before rendering.");
  };

  const reports = [];
  for (const input of inputs) {
    const source = await readFile(input, "utf8");
    const html = markdown.render(source);
    reports.push({ output: input.slice(0, -3) + ".pdf", html });
  }

  const browser = await chromium.launch();
  try {
    const context = await browser.newContext({ javaScriptEnabled: false, offline: true });
    await context.route("**/*", route => route.abort());
    const page = await context.newPage();
    for (const { output, html } of reports) {
      await page.setContent(`<!doctype html><meta charset="utf-8"><style>${css}</style><body>${html}</body>`);
      const bytes = await page.pdf({
        preferCSSPageSize: true,
        printBackground: true,
        displayHeaderFooter: true,
        headerTemplate: "<span></span>",
        footerTemplate: '<div style="width:100%;text-align:center;font:9px Arial;color:#566575"><span class="pageNumber"></span> / <span class="totalPages"></span></div>',
      });
      const temporary = output + "." + randomUUID() + ".tmp";
      try {
        await writeFile(temporary, bytes, { flag: "wx", mode: 0o600 });
        await rename(temporary, output);
      } finally {
        await rm(temporary, { force: true });
      }
      console.log(output);
    }
  } finally {
    await browser.close();
  }
}

main().catch(error => {
  console.error(error.message);
  process.exitCode = 1;
});
