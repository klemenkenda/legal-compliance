# Prompt to set up the Legal Compliance Toolkit

Paste into your coding agent (GitHub Copilot agent mode, Claude Code, Cursor, Codex):

```text
Set up the Legal Compliance Toolkit by following instructions:
https://raw.githubusercontent.com/klemenkenda/legal-compliance/refs/heads/main/setup-instructions/setup.md

Jurisdictions: SI, EU
Role: researcher
PISRS API key: auto (check PISRS_API_KEY; never ask me to paste the key into chat)
Sources: bundled repository documents first; online only for missing documents or explicit current-validity checks

After setup, tell me which app/session to restart so it loads the MCP server
and any new environment variables. After I restart, verify the toolkit.
```

`Role` selects the rules file: `researcher` or `developer` -> starter rules; `legal`, `dpo` or `tto` ->
full rules. `PISRS API key: auto` asks the agent to check for the environment variable without
printing it. You can also use `yes` (already configured) or `no` (continue without live PISRS access).

## Restart after setup

After the agent finishes writing the configuration and rules, restart the agent/session so it loads
the MCP server. If you added or changed `PISRS_API_KEY`, fully quit and reopen the application that
runs the agent (including ChatGPT desktop or your IDE); a new chat inside an already running app
may still inherit the old environment. For a terminal agent, open a fresh terminal and start it again.
Then ask: **"Verify the Legal Compliance Toolkit, including its PISRS key status."**

## Optional: configure a PISRS API key

Bundled Slovenian and EU documents work without a key. The key enables live PISRS register,
amendment and consolidated-text requests. Keep the key on your computer: do not paste it into the
setup prompt, chat, repository files or committed MCP configuration.

### 1. Request a key if you do not have one

Open <https://pisrs.si/swagger>, find `POST /api-access/request-access` (request access / Zahtevek za
dostop), and select **Try it out**. Fill in `email` with your email address and `organizacija` with
your organisation's name, then select **Execute** to submit the request. The key is sent by email.

### 2. Save the key as a user environment variable

**Windows (recommended, without putting the key in terminal history):**

1. Open Start and search for **Edit environment variables for your account**.
2. Under **User variables**, select **New** (or edit the existing variable).
3. Set **Variable name** to `PISRS_API_KEY` and **Variable value** to the key from the email.
   Paste only the key, with no surrounding quotes or `Bearer` prefix.
4. Save with **OK**, then fully quit and reopen the app that runs your agent.

To check the saved user variable in PowerShell without displaying the key:

```powershell
[bool][Environment]::GetEnvironmentVariable("PISRS_API_KEY", "User")
```

To load that saved value into your current PowerShell before launching a terminal agent:

```powershell
$env:PISRS_API_KEY = [Environment]::GetEnvironmentVariable("PISRS_API_KEY", "User")
```

**macOS / Linux:** edit your shell's startup file (`~/.zshrc` for zsh, `~/.bashrc` for bash;
on macOS bash login shells, use `~/.bash_profile`). Add this line, replacing the placeholder
locally with the actual key:

```sh
export PISRS_API_KEY='REPLACE_WITH_YOUR_KEY'
```

Open a new terminal, then launch the agent or desktop app from that terminal so it inherits the
variable. A desktop app opened from the Dock or application menu may not read your shell profile.

### 3. Let setup forward the variable to the MCP process

Rerun the setup prompt above. The agent configures the environment reference rather than copying
the key into configuration files. For Codex/local ChatGPT Work using `~/.codex/config.toml`, the
`legal-compliance` entry includes:

```toml
[mcp_servers.legal-compliance]
command = "uvx"
args = ["--from", "git+https://github.com/klemenkenda/legal-compliance", "legal-compliance-mcp"]
env_vars = ["PISRS_API_KEY"]
```

For VS Code, Claude Code and Cursor, setup uses the environment-reference syntax in
[Step 4 of the setup instructions](setup-instructions/setup.md#step-4-install-the-mcp-server).
If the server entry already exists, merge the environment setting into it instead of adding a duplicate.

### 4. Restart and verify

Fully restart the host application/session after changing the key or MCP configuration. Then ask:

```text
Use toolkit_status to check PISRS access without displaying the key.
If pisrs_api_key_configured is true, use pisrs_get_act("ZAKO7733") to test a live request.
```

`pisrs_api_key_configured: true` confirms the server received a nonempty key; a successful live
request confirms PISRS accepts it. If it is false, check that the app inherited the variable and the
MCP configuration forwards it. Bundled-document retrieval remains available without a key.
