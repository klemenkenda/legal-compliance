---
name: employee-inventions-tech-transfer
description: Ownership and exploitation of results created by employees of a research organisation - employee inventions (ZPILDR) and their remuneration, patents (ZIL-1), copyright in software and works created in employment (ZASP), trade secrets (ZPosS), licensing or assigning IP to a spin-off, open-source releases, IP clauses in Horizon Europe and consortium agreements. Applies when the user asks who owns code, a model, a dataset or an invention, whether researchers can take results to their start-up, how to license to a spin-off, or about inventor remuneration. NOT for the corporate procedure of founding a spin-off by a public research organisation (use research-and-innovation-law).
metadata:
  version: "1"
  jurisdiction: SI, EU
  sources_checked: "2026-11-26"
---

# Employee inventions and technology transfer

Read bundled base documents first with `search_local_documents` and `read_local_document`.
Use the online steps below for missing documents or explicit current-validity checks. A saved copy
is a snapshot: cite its version and label current validity `[not verified]` unless checked online.
For live EU checks pass `source="online"` to `eurlex_lookup` / `eurlex_get_text`.

Load `legal-research-method` first. Acts: ZPILDR (look up: `pisrs_find_acts("ZPILDR")`), ZIL-1 `ZAKO1668`,
ZASP `ZAKO403`, ZPosS `ZAKO7758`, ZZrID `ZAKO7733` (77. člen refers to remuneration of inventors under the
employee-inventions law).

## Separate the result types first

| Result | Main act | What to check |
| --- | --- | --- |
| Invention (patentable) | ZPILDR, ZIL-1 | Service vs. free invention, notification duty and deadlines, employer's claim, remuneration |
| Software, documentation | ZASP (computer programs, works created in employment) | Which economic rights pass to the employer and for how long |
| Database / dataset | ZASP (database maker's right), Database Directive | Who made the substantial investment |
| Trained model weights | Not a clear category | Treat as software/data + trade secret; flag `[interpretation]` |
| Know-how | ZPosS | Reasonable secrecy measures in place? |

Read the relevant articles with `pisrs_get_text` - do not quote durations or percentages from memory.

## Steps

1. Establish who created it, under which contract (employment, student, external), and with which
   funding (national programme, Horizon Europe, industry contract).
2. Check funding obligations: Horizon Europe MGA (ownership by the beneficiary that generated results,
   access rights, exploitation duties, notice before transfer), consortium agreement, industry contract.
3. Apply the statutory default (ZPILDR / ZASP) and then the institute's internal rules on IP.
4. For a spin-off: licence vs. assignment vs. contribution in kind (ZZrID 77. člen requires valuation of IP
   contributed to a company). Conflict of interest of researchers who are also founders.
5. Open-source release: compatible with funding obligations and with partners' rights? Choose licence;
   check third-party code licences and the training data provenance (`copyright-text-and-data-mining`).

Always end with: decisions on ownership and remuneration belong to the institute's technology-transfer
office / legal office.
