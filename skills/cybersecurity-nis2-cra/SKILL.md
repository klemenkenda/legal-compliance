---
name: cybersecurity-nis2-cra
description: Cybersecurity obligations - NIS2 Directive (EU) 2022/2555 as transposed by Slovenian ZInfV-1 (essential/important entities, research organisations, risk management, incident reporting) and the Cyber Resilience Act (Regulation (EU) 2024/2847) for products with digital elements, incl. software and open-source stewards (vulnerability reporting from 11 Sep 2026, full application 11 Dec 2027). Applies when an organisation asks if it is a NIS2 entity, when shipping software or connected devices to the EU market, handling vulnerabilities, SBOMs or CE marking for software, or the user mentions NIS2, ZInfV-1, CRA, SIRT, incident reporting. NOT for AI-specific robustness duties (use eu-ai-act).
metadata:
  version: "1"
  jurisdiction: EU, SI
  sources_checked: "2026-11-26"
---

# NIS2 / ZInfV-1 and the Cyber Resilience Act

Read bundled base documents first with `search_local_documents` and `read_local_document`.
Use the online steps below for missing documents or explicit current-validity checks. A saved copy
is a snapshot: cite its version and label current validity `[not verified]` unless checked online.
For live EU checks pass `source="online"` to `eurlex_lookup` / `eurlex_get_text`.

Load `legal-research-method` first.

## ZInfV-1 `ZAKO8934` (Ur. l. RS 40/25) - transposes NIS2 `32022L2555`

1. Is the organisation in scope? Sector annexes, size, and special categories. ZInfV-1 defines a
   **research organisation** as an entity whose main activity is applied research or experimental
   development for commercial use of results, **excluding academic and other educational institutions**
   (definitions article, point 45). Public infrastructure institutes founded under ZZrID appear in the
   definition of state-level public administration entities (point 66). Read both and the annexes before
   deciding.
2. Essential vs. important entity; registration duty.
3. Risk-management measures, management body responsibility, supply-chain security.
4. Incident notification stages and deadlines - read the articles; do not quote hours from memory.
5. Competent authority and CSIRT (incl. the academic CSIRT at ARNES for its constituency).

## Cyber Resilience Act `32024R2847`

Application (Art. 71, verified 2026-11-26):

| Date | What applies |
| --- | --- |
| 11 Jun 2026 | Chapter IV (notification of conformity assessment bodies) |
| 11 Sep 2026 | **Art. 14 reporting** of actively exploited vulnerabilities and severe incidents - also for products already on the market (Art. 69(3)) |
| 11 Dec 2027 | All other obligations; products placed before then are covered only after substantial modification (Art. 69(2)) |

Steps: is it a product with digital elements made available on the market (commercial activity)? Default,
important (Annex III) or critical (Annex IV) class; essential requirements (Annex I); conformity
assessment; vulnerability handling; support period; SBOM; open-source steward regime for non-profit
stewards. Research prototypes not made available on the market are generally out of scope - check the
"making available" and commercial-activity recitals `[interpretation]`.

Related: Cybersecurity Act `32019R0881` (certification), Product Liability Directive `32024L2853`
(software is a product; cybersecurity defects).
