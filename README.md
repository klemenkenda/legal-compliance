# Legal Compliance Toolkit

Makes AI coding agents (GitHub Copilot, Claude Code, Cursor, Codex) look up **Slovenian and EU law in the
official sources** instead of answering from training data. Built by E3 (Department of Artificial
Intelligence, Jožef Stefan Institute) for research groups that take results to market, and for spin-offs
such as Senira.

It follows the pattern of the [Agent Toolkit for AWS](https://github.com/aws/agent-toolkit-for-aws):
a short prompt points the agent to a setup runbook, the runbook installs an MCP server plus rules, and
the rules make the agent search the skills and read the source text before it answers.

## Quick start

Paste this into your agent (also in [LEGAL-MCP-PROMPT.md](LEGAL-MCP-PROMPT.md)):

```text
Set up the Legal Compliance Toolkit by following instructions:
https://raw.githubusercontent.com/klemenkenda/legal-compliance/refs/heads/main/setup-instructions/setup.md

Jurisdictions: SI, EU
Role: researcher
```

## Bundled documents first

Installations include the base documents in `resources/` (PDF, DOCX and Markdown), including EU and
Slovenian laws and official guidance. After loading a skill, use `search_local_documents("GDPR")`
and `read_local_document("32016R0679", article="6")`. Slovenian texts can be read with a PISRS id,
e.g. `read_local_document("ZAKO7959", article="68")`, without an API key. Search matches titles,
filenames and identifiers, not the full text. Images/archives have repository links for inspection.

`eurlex_search` searches bundled EU acts first; `eurlex_lookup` and `eurlex_get_text` prefer exact bundled identifiers in the requested language
(English for bundled CELEX documents), with online fallback when missing. Set `source="online"`
for an explicit CELLAR check. PISRS register tools remain online for current metadata/amendments.
Saved documents are snapshots; their current validity is **not verified**. Cite the saved version
and check online when current validity is required. Use `LEGAL_RESOURCES_DIR` to override the bundle.
The complete source-document bundle is included in the installed wheel and Docker image.

Existing users: refresh the installed package (`uvx --refresh --from git+https://github.com/klemenkenda/legal-compliance legal-compliance-mcp`), rerun the setup prompt to
update the toolkit rules, and restart the agent. Existing sessions do not pick up code/rules updates.

## What you get

| Piece | Where | Purpose |
| --- | --- | --- |
| MCP server `legal-compliance` | [src/legal_compliance_mcp](src/legal_compliance_mcp) | Skill search, EUR-Lex/CELLAR lookups and texts, PISRS register, consolidated texts and code lists |
| Skills | [skills/](skills) | One folder per topic, `SKILL.md` + `references/` |
| Rules | [rules/](rules) | Appended to `AGENTS.md` / `CLAUDE.md` / `.github/copilot-instructions.md` |
| Setup runbook | [setup-instructions/](setup-instructions) | Written for the agent; idempotent |
| Plugin manifests | [.claude-plugin/](.claude-plugin), [.mcp.json](.mcp.json) | Install as a Claude Code plugin |

### Skills

| Skill | Covers |
| --- | --- |
| `legal-research-method` | How to find, read, date and cite SI/EU law with the tools; mandatory first skill |
| `eu-ai-act` | Regulation (EU) 2024/1689 as amended by (EU) 2026/1744 (Digital Omnibus on AI), research exemption, path to market, Slovenian ZIUDHPUI |
| `gdpr-research-data` | GDPR + ZVOP-2 for research and product data, Art. 89 safeguards |
| `copyright-text-and-data-mining` | DSM Directive Arts 3-4, ZASP 57.a/57.b, AI Act Art. 53 copyright policy, training data provenance |
| `research-and-innovation-law` | ZZrID, research organisations, knowledge transfer, spin-offs |
| `employee-inventions-tech-transfer` | ZPILDR, ownership and remuneration of inventions, software/copyright of employees, licensing to spin-offs |
| `eu-data-law` | Data Act, Data Governance Act, Open Data Directive / research data |
| `cybersecurity-nis2-cra` | NIS2 / ZInfV-1, Cyber Resilience Act for software products |
| `compliance-review` | Review a repository or product against the above, findings with citations |

### Sources

| Source | Access | Used for |
| --- | --- | --- |
| [PISRS API](https://pisrs.si/swagger) (`https://pisrs.si/extapi`) | API key (`X-API-Key`), free, issued by Služba Vlade RS za zakonodajo on request. Code lists are public. | Slovenian register, validity, amendments, unofficial consolidated texts (NPB), local acts, EU-transposition register |
| Publications Office CELLAR | Public, no key ([SPARQL](https://publications.europa.eu/webapi/rdf/sparql), `http://publications.europa.eu/resource/celex/{CELEX}`) | EU acts metadata, amendments, consolidated versions, XHTML text in all EU languages |

`eur-lex.europa.eu` pages answer automated clients with a bot challenge, so the server reads texts
from CELLAR and only emits EUR-Lex links for humans.

## Local development

```powershell
uv sync
uv run pytest -m "not live"        # offline tests
uv run pytest -m live              # hits PISRS code lists and CELLAR
uv run python tools/validate.py    # skill frontmatter + links
uv run legal-compliance-mcp        # stdio MCP server
```

Set `PISRS_API_KEY` for the PISRS tools. `LEGAL_SKILLS_DIR` overrides the skills folder,
`LEGAL_MCP_CACHE_DIR` the cache of PISRS act lists (refreshed every 12 h; PISRS updates daily by 07:00).

See [PLAN.md](PLAN.md) for design and roadmap and [CONTRIBUTING.md](CONTRIBUTING.md) for how to write skills.

## Docker on Atena

From a checkout on `atena.ijs.si`, run `bash tools/deploy-atena.sh`. This builds the image,
selects an unused TCP port in 5001–5010, and starts `legal-compliance` with automatic restart.
It refuses to replace an existing container. The Streamable HTTP MCP endpoint is `/mcp`;
`/health` is the container health endpoint. The original stdio entry point remains available.

Optionally put `PISRS_API_KEY=...` in a private `.env.atena` file on the server before deployment.
The Docker build excludes that file. `LEGAL_BIND_ADDRESS` controls the published interface
(default `0.0.0.0`). For access through an HTTPS reverse proxy, set `LEGAL_ALLOWED_HOSTS`
and, if needed, `LEGAL_ALLOWED_ORIGINS` in `.env.atena` to the proxy's hostname and origins.
The deployment script prints an HTTP address; HTTPS and external reachability must be
configured and verified separately before using it as a ChatGPT web connection.

## Disclaimer

Output produced with this toolkit is legal information, not legal advice. PISRS itself states that its
content is informative and that only the electronic edition of Uradni list RS is authentic; EU consolidated
versions have no legal effect. Have a lawyer, the institute's legal office or the DPO review decisions.
