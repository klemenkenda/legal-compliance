# Setup troubleshooting

## Step 2: uv

- `uv` installed but not found: the installer adds `~/.local/bin` (macOS/Linux) or
  `%USERPROFILE%\.local\bin` (Windows) to `PATH` for new shells only. Open a new terminal or call uv by
  full path.
- Corporate proxy: set `HTTPS_PROXY` before installing; `uv` honours it.
- Python missing: `uv` downloads a managed Python (>= 3.11) automatically on first `uvx` run.

## Step 3: PISRS

- HTTP 498 "Za dostop do vsebine je potrebno podati API žeton!": key missing or not passed to the server
  process. The agent's MCP config must forward `PISRS_API_KEY` (see Step 4 `env`). After `setx` on
  Windows, restart VS Code / the terminal so the variable is inherited.
- Key rejected: request a new one through `POST /api-access/request-access` at <https://pisrs.si/swagger>.
- Data seems a day old: PISRS refreshes once a day (normally by 07:00); the server caches act lists for
  12 h in `LEGAL_MCP_CACHE_DIR` (default `%LOCALAPPDATA%\legal-compliance-mcp` or `~/.cache/legal-compliance-mcp`).
  Delete the cache folder to force a refresh.

## Step 4: MCP

- Existing config has comments (VS Code `mcp.json` allows JSONC): edit textually, keep comments, do not
  re-serialise the whole file.
- Duplicate entries after re-running: keep one `legal-compliance` entry, remove the others.
- `uvx` cannot clone from GitHub (no git, offline): clone/download the repository and use
  `"command": "uv", "args": ["run", "--directory", "<path-to-repo>", "legal-compliance-mcp"]`.
- `${env:PISRS_API_KEY}` is VS Code syntax; Claude Code and Cursor use `${PISRS_API_KEY}`.

## Step 5: Verify

- `local_documents` is zero or bundled files are missing: update the package and restart the agent.
  Wheels and Docker images must include `resources/`. `LEGAL_RESOURCES_DIR` can point to a complete
  repository `resources/` folder containing `_download_log.json` and its document files.
- Article/annex not found in a PDF: use `read_local_document` without a heading and paginate the
  text. Images/scans may need visual inspection or OCR; do not infer their content from filenames.
- Existing users still see online-first behavior: refresh the uvx package cache, rerun setup to
  replace the toolkit's marked rules block, and restart the agent. Saved copies do not verify current law.

- Tools not visible: the agent loads MCP servers at start. Reload the window (VS Code: *Developer:
  Reload Window*) or start a new Claude Code session; in VS Code, check *MCP: List Servers* and the
  server's output log.
- `eurlex_*` timeouts: CELLAR SPARQL can be slow for broad searches. Retry with `act_types` and
  `year_from`, or call `eurlex_get_text` with `article=`.
- `eur-lex.europa.eu` returns HTTP 202 / a challenge page: expected for automated clients; the server
  reads from CELLAR instead. Do not try to scrape EUR-Lex.
- `skills directory not found`: set `LEGAL_SKILLS_DIR` to the repo's `skills/` folder.

## Step 7: Rules

- Two BEGIN markers: merge into one block with the newest rules text.
- Project rules conflict with toolkit rules: project rules win; do not edit them.
