# Render report PDFs

Keep the Markdown sources in the customer’s report directory. The renderer writes a same-named
A4 PDF beside each source and replaces any previous PDF at that path. It supports headings,
tables, lists and links. It escapes raw HTML and rejects embedded images. Conversion runs
offline after setup. For a PDF that circulates on its own, name and date the evidence in the
text. Use an absolute HTTPS link when readers need a clickable source. Relative file links
resolve in the editable Markdown.

The helper requires Node.js 20 or later, `markdown-it`, `playwright` and the matching
Playwright Chromium. Resolve the installed skill directory and report file paths before
changing directories. Run the helper **from the directory that holds the dependencies**.
Reuse compatible packages from the site when available. For an isolated installation in a
POSIX shell, start in the directory containing this `SKILL.md`:

```sh
skill_dir="$PWD"
tools_dir="$(mktemp -d)"
cd "$tools_dir"
npm install --ignore-scripts --no-save --no-package-lock markdown-it@14.3.2 playwright@1.64.1
npx --no-install playwright install chromium
node --test "$skill_dir/scripts/render-pdf.test.mjs"
```

On a Linux host missing browser system libraries, follow Playwright's
[system dependency instructions](https://playwright.dev/docs/browsers#install-system-dependencies).
From the same tools directory, set `report_dir` to the absolute path of the report edition
and run:

```sh
node "$skill_dir/scripts/render-pdf.mjs" "$report_dir/01-client.md" "$report_dir/02-interne.md" "$report_dir/03-google-ads.md"
```

Open every page of each PDF or rasterize it with a local PDF viewer. Check reading order,
table headers, page breaks, accents, footers and agreement with the source. Resolve clipping
or an orphan heading before delivery. Delete the temporary tools directory when finished.
