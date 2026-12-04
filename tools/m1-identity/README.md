# M1 contract validation

Run from the documentation repository root. Use Python 3.11 or later,
Node.js 22 or later, and Git. The Python tools validate synthetic fixtures,
integrity hashes, proposed DTOs, safe-response examples, the ERD, and
OpenAPI snippets. They require no application environment or database.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r tools/m1-identity/requirements.txt
.venv/bin/python tools/m1-identity/validate_fixtures.py
.venv/bin/python tools/m1-identity/check_schema.py
npm ci --prefix tools/m1-identity
node tools/m1-identity/validate_links.mjs
node tools/m1-identity/validate_links.mjs --render
```

Run the Python validators without `-O`, which disables their assertions.
`check_cors.py` replays the three CORS fixtures through the pinned Starlette
`CORSMiddleware`. Run it with the `api-server` locked environment, for example
`<api-server>/.venv/bin/python tools/m1-identity/check_cors.py`.

Mermaid rendering requires a Chromium browser usable with its normal
sandbox. Puppeteer can install one. To use an installed Chrome, set
`PUPPETEER_EXECUTABLE_PATH` to its executable and install dependencies with
`PUPPETEER_SKIP_DOWNLOAD=true`. Rendering writes only temporary files.
The link checker resolves relative Markdown targets and GitHub-style
heading anchors. Its scope is Markdown changed from PR #7's pinned base
plus untracked Markdown. Set `M1_DOCS_BASE` for another reviewed diff base.
Use a Git checkout with that commit available.

For the default Markdown lint report, pass the changed Markdown files to
`tools/m1-identity/node_modules/.bin/markdownlint-cli2`. The repository has
no M1 lint config or strict 80-column rule. Keep the historical 016 source
verbatim. Static schema and mock checks do not verify implementation,
browser isolation, live provider behavior, or database migrations.
