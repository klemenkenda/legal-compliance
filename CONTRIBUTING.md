# Contributing

## Writing a skill

One folder per skill under [skills/](skills), named in kebab-case:

```text
skills/<name>/
├── SKILL.md          # frontmatter + instructions for the agent
└── references/       # optional: longer tables, timelines, templates (*.md)
```

`SKILL.md` starts with:

```yaml
---
name: <name, same as folder>
description: <what it covers>. Applies when <situations, keywords in SI and EN>. NOT for <neighbouring topics> (use <other-skill>).
metadata:
  version: "1"
  jurisdiction: EU, SI
  sources_checked: "YYYY-MM-DD"
---
```

The description is what `search_documentation` ranks and what the agent reads to choose a skill: include
the act names, abbreviations (ZVOP-2, CRA ...) and the user's likely words in both languages. Keep it on
one line - the frontmatter parser is deliberately minimal.

Body guidelines:

- Tell the agent **how to find and read** the provision (identifier, tool, article), not only what it says.
- Every fact about the law states its source article and was checked against the text on
  `sources_checked`. Do not write durations, thresholds, fines or deadlines you did not verify.
- Mark guidance as `[guidance]` and proposals as `[proposal]`.
- Mention files in `references/` as `` `references/<file>.md` `` - the validator checks that they exist.
- Write in English; keep Slovenian terms where they are the search key (`člen`, `NPB`, act titles).

## Updating when the law changes

1. Update the facts in the skill and its references, and bump `sources_checked`.
2. Update [skills/legal-research-method/references/identifiers.md](skills/legal-research-method/references/identifiers.md)
   for new acts or consolidated versions.
3. Add the source to `tools/sources.json` and rerun `tools/download_resources.py` if it belongs in `resources/`.

## Checks

```powershell
uv run python tools/validate.py
uv run pytest -m "not live"
```
