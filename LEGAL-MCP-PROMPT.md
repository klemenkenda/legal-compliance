# Prompt to set up the Legal Compliance Toolkit

Paste into your coding agent (GitHub Copilot agent mode, Claude Code, Cursor, Codex):

```text
Set up the Legal Compliance Toolkit by following instructions:
https://raw.githubusercontent.com/klemenkenda/legal-compliance/refs/heads/main/setup-instructions/setup.md

Jurisdictions: SI, EU
Role: researcher
```

`Role` selects the rules file: `researcher` or `developer` -> starter rules; `legal`, `dpo` or `tto` ->
full rules. Add `PISRS API key: yes` if you already have a key in the `PISRS_API_KEY` environment variable.
