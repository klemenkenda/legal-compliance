# Legal Compliance Toolkit - setup instructions for the agent

You are an AI coding agent. Follow these steps in order to install the Legal Compliance Toolkit for the
user. Each step has a success criterion; if it fails, follow the linked section of
[setup-troubleshooting.md](setup-troubleshooting.md) and do not skip ahead silently.

Repository: `https://github.com/klemenkenda/legal-compliance` (raw base:
`https://raw.githubusercontent.com/klemenkenda/legal-compliance/refs/heads/main/`).

Rules for you during setup:

- Ask for all missing inputs in **one** message, then proceed without further questions unless a step fails.
- Never ask the user to paste an API key or password into the chat.
- Change only the entries this toolkit owns. Never remove or rewrite other MCP servers or rules.
- Prefer bundled repository documents for base laws and guidance. Online tools are for missing
  documents or explicit current-validity checks; saved copies do not prove current validity.
- Re-running setup must be safe: detect what already exists and update it in place.

## Before you start: inputs

From the user's prompt, take:

| Input | Values | Default |
| --- | --- | --- |
| Jurisdictions | `SI`, `EU` | `SI, EU` |
| Role | `researcher`, `developer`, `legal`, `dpo`, `tto` | `researcher` |
| PISRS API key | `auto` (check `PISRS_API_KEY`) / `yes` (already configured) / `no` | `auto` |

Also determine the scope: **project** (current repository, default) or **user** (all projects). Ask only
if the user's prompt implies something unusual.

## Step 1: Detect OS and agent

Detect the OS (Windows / macOS / Linux) and which agent you are, and which other agents are configured in
this project (presence of `.vscode/`, `.github/copilot-instructions.md`, `CLAUDE.md`, `.mcp.json`,
`.cursor/`, `AGENTS.md`, `.kiro/`).

Success: you can name the OS, the shell and the target config files from the table in Step 4.

## Step 2: Ensure `uv` is installed

Run `uv --version`. If missing, install it:

- Windows (PowerShell): `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"`
- macOS / Linux: `curl -LsSf https://astral.sh/uv/install.sh | sh`

Then open a new shell or add uv's bin directory to `PATH` for this session.

Success: `uv --version` prints a version. Troubleshooting: [#step-2-uv](setup-troubleshooting.md#step-2-uv).

## Step 3: PISRS API access

Live Slovenian register and text requests need a free API key from Slu?ba Vlade RS za zakonodajo.
Bundled Slovenian documents do not. Check whether `PISRS_API_KEY` is nonempty in the current process
without printing its value. On Windows, if it is missing in this process, also check whether a user
variable is saved; report that a full host-app restart is needed if the app has not inherited it yet.
Treat `auto` as this check, and `yes` as a request to confirm the variable is actually available.

- Key present in the current process: configure forwarding in Step 4 and continue.
- Key absent or user chose `no`: continue setup without live PISRS access. Link to the
  [exact key setup instructions](../LEGAL-MCP-PROMPT.md#optional-configure-a-pisrs-api-key).
  Explain that they can request a key at <https://pisrs.si/swagger> using
  `POST /api-access/request-access` with `email` and `organizacija`, then save the emailed key as the
  user environment variable `PISRS_API_KEY`. Do not ask them to paste the key into chat or write its
  value into repository/configuration files.
- On Windows, recommend **Edit environment variables for your account > User variables > New**;
  name `PISRS_API_KEY`, value the actual key without quotes or a `Bearer` prefix. On macOS/Linux,
  follow the shell-profile instructions in the link and launch the agent from that shell.
- After a key is added or changed, require a full restart of the host application (ChatGPT desktop,
  IDE, or terminal agent from a fresh terminal), not just a new chat in an existing process.

Success: you know whether the key is present. Troubleshooting: [#step-3-pisrs](setup-troubleshooting.md#step-3-pisrs).

## Step 4: Install the MCP server

Server command (same for all agents):

```text
uvx --from git+https://github.com/klemenkenda/legal-compliance legal-compliance-mcp
```

Add a server named `legal-compliance` to each detected agent's config, merging into existing JSON:

| Agent | Project file | Entry |
| --- | --- | --- |
| VS Code / GitHub Copilot | `.vscode/mcp.json` | `"servers": {"legal-compliance": {"type": "stdio", "command": "uvx", "args": [...], "env": {"PISRS_API_KEY": "${env:PISRS_API_KEY}"}}}` |
| Claude Code | `.mcp.json` | `"mcpServers": {"legal-compliance": {"command": "uvx", "args": [...], "env": {"PISRS_API_KEY": "${PISRS_API_KEY}"}}}` |
| Cursor | `.cursor/mcp.json` | same shape as Claude Code |
| Codex | `~/.codex/config.toml` | `[mcp_servers.legal-compliance]` with `command`, `args`, `env_vars = ["PISRS_API_KEY"]` |

`args` is `["--from", "git+https://github.com/klemenkenda/legal-compliance", "legal-compliance-mcp"]`.
For Claude Code you may instead install the plugin: `/plugin marketplace add klemenkenda/legal-compliance`
then `/plugin install legal-compliance@legal-compliance` - this installs server and skills together.

Success: the config file is valid JSON/TOML and contains exactly one `legal-compliance` entry.
Troubleshooting: [#step-4-mcp](setup-troubleshooting.md#step-4-mcp).

## Step 5: Verify

Pre-fetch the package so the first agent start is fast:
`uv tool install --force git+https://github.com/klemenkenda/legal-compliance` (optional). Then ask the user to
restart the agent/session so it picks up the server. If an environment variable was added or changed,
fully quit and reopen the host application (or launch the terminal agent from a fresh terminal). A new
chat in the same running app may retain the old environment. After restart, call:

1. `toolkit_status` -> lists skills, a nonzero `local_documents` count and PISRS key status.
2. `search_documentation("is our chatbot high-risk under the AI Act")` -> top skill `eu-ai-act`.
3. `search_local_documents("32016R0679")` -> the bundled GDPR document.
4. `read_local_document("32016R0679", article="6")` -> `found: true` and source text, offline.
5. `read_local_document("ZAKO7959", article="68")` -> bundled ZVOP-2 text, no API key required.

Online checks are optional: use `eurlex_lookup("32024R1689", source="online")` for current validity,
and `pisrs_get_act("ZAKO7733")` when the key is set. A true `pisrs_api_key_configured` status means
the server received a key; only a successful live request confirms the key is accepted. Do not require online access to read bundled laws.
For an existing installation, refresh the installed package and its cache (`uv tool install --force --reinstall git+https://github.com/klemenkenda/legal-compliance`) before restarting the agent.

If you cannot call MCP tools before a restart, tell the user to restart and then run "verify the Legal
Compliance Toolkit" - and do Steps 6-7 now.

Success: all calls return data without `error`. Troubleshooting: [#step-5-verify](setup-troubleshooting.md#step-5-verify).

## Step 6: Skills (optional for agents with MCP)

Skills are served by the MCP server (`retrieve_skill`), so no copy is required. If the agent supports
native skills and the user wants them offline, copy `skills/<name>/` from the repository into
`.claude/skills/` (Claude Code) or `.github/skills/` (Copilot).

Success: either skipped deliberately or the folders exist with `SKILL.md`.

## Step 7: Rules

Choose the rules file by role: `researcher`, `developer` -> `rules/legal-starter-rules.md`;
`legal`, `dpo`, `tto` -> `rules/legal-agent-rules.md`. Fetch it from the raw base URL.

Target file per agent:

| Agent | Rules file |
| --- | --- |
| GitHub Copilot (VS Code) | `.github/copilot-instructions.md` (or `AGENTS.md` if it exists) |
| Claude Code | `CLAUDE.md` |
| Codex | `AGENTS.md` |
| Cursor | `.cursor/rules/legal-compliance.mdc` |
| Kiro | `.kiro/steering/legal-compliance.md` |

Insert the block between `<!-- BEGIN Legal Compliance Toolkit rules -->` and
`<!-- END Legal Compliance Toolkit rules -->`. If the markers exist, replace only the text between them;
otherwise append the block at the end of the file. Create the file if missing.

Success: the file contains exactly one BEGIN/END pair. Troubleshooting: [#step-7-rules](setup-troubleshooting.md#step-7-rules).

## Done

Report to the user in a short list: OS, agents configured, files changed, PISRS key status, verification
results, and what to do next (restart, request a key). Remind them that output is legal information, not
legal advice.
