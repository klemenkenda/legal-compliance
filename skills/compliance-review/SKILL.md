---
name: compliance-review
description: Reviews a repository, product or research project against the toolkit's regulations (AI Act, GDPR/ZVOP-2, copyright/TDM, data law, NIS2/CRA, research and IP rules) and produces evidence-backed findings with article citations, severity and remediation. Applies when the user asks for a compliance check, legal review, audit, readiness assessment, "what do we need before launch", or to prepare for a spin-off, investor due diligence or a grant ethics review. NOT for answering a single legal question (load the topic skill directly).
metadata:
  version: "1"
  jurisdiction: SI, EU
  sources_checked: "2026-11-26"
---

# Compliance review

Read bundled base documents first with `search_local_documents` and `read_local_document`.
Use the online steps below for missing documents or explicit current-validity checks. A saved copy
is a snapshot: cite its version and label current validity `[not verified]` unless checked online.
For live EU checks pass `source="online"` to `eurlex_lookup` / `eurlex_get_text`.

Load `legal-research-method` first; load each topic skill when its area turns out to be relevant.

## 1. Scope (ask in one message if not given)

- What the system does, who uses it, where (EU/SI), and its stage: research prototype, pilot, product.
- Who will place it on the market or use it (institute, spin-off, partner).
- Data used (personal? special categories? third-party content?).
- Funding (Horizon Europe, national, industry).

## 2. Gather evidence from the repo

Look for, and quote file paths for, what you find:

| Evidence | Where to look |
| --- | --- |
| AI components, model use, training code | `*.py`, notebooks, `requirements*`, `pyproject.toml`, model cards |
| Third-party models/APIs and their hosting region | config, `.env.example`, SDK imports |
| Personal data fields, logging, retention | schemas, DB migrations, log config |
| Datasets and their licences | `data/`, download scripts, `DATASETS.md`, dataset cards |
| User-facing disclosure / labelling of AI output | UI code, templates |
| Cookies / trackers | frontend code, analytics snippets |
| Dependency licences, SBOM, security policy | lockfiles, `LICENSE`, `SECURITY.md` |

## 3. Assess per area

For each relevant area: retrieve the provision with the tools, compare with the evidence, and record a
finding. Do not create findings for areas that do not apply - list them under "Not applicable" with the
reason.

## 4. Report

Use `references/report-template.md`. Each finding: ID, area, severity, the requirement `[text]` with
citation, evidence (file:line), gap, remediation, owner (engineering / DPO / legal / TTO), deadline driven
by the application date.

Severity:
- **High** - prohibited practice, missing legal basis, obligation already applicable and unmet.
- **Medium** - obligation applicable within 12 months, or a documentation gap that blocks launch.
- **Low** - good practice, guidance not law, or obligation further out.

End with "Limits of this review": sources not retrieved, facts assumed, and the statement that this is not
legal advice.
