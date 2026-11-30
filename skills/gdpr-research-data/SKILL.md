---
name: gdpr-research-data
description: GDPR (Regulation (EU) 2016/679) together with Slovenian ZVOP-2 for research and product data - legal basis, special categories, research processing under GDPR Art. 89 and ZVOP-2 Arts 68-69, pseudonymisation vs anonymisation, DPIA, controller/processor in consortia, international transfers, AI training on personal data and web scraping. Applies when a project collects, reuses, shares or trains models on personal data, or the user mentions GDPR, ZVOP-2, osebni podatki, obdelava osebnih podatkov za raziskovanje, privolitev, ocena učinka, DPIA, consent, anonymisation, data sharing agreement or Informacijski pooblaščenec. NOT for non-personal data sharing rules (use eu-data-law) or AI Act classification (use eu-ai-act).
metadata:
  version: "1"
  jurisdiction: EU, SI
  sources_checked: "2026-11-26"
---

# GDPR and ZVOP-2 for research and product data

Read bundled base documents first with `search_local_documents` and `read_local_document`.
Use the online steps below for missing documents or explicit current-validity checks. A saved copy
is a snapshot: cite its version and label current validity `[not verified]` unless checked online.
For live EU checks pass `source="online"` to `eurlex_lookup` / `eurlex_get_text`.

Load `legal-research-method` first. Acts: GDPR `32016R0679`; ZVOP-2 `ZAKO7959` (Ur. l. RS 163/22).
Note the pending Digital Omnibus proposal `52025PC0837` would amend the GDPR - it is a **proposal**;
check its status before mentioning it and never apply it as law.

## Checklist

1. **Personal data at all?** GDPR Art. 4(1), (5). Pseudonymised data is personal data; anonymisation is a
   high bar. EDPB Guidelines 01/2025 (pseudonymisation) and 02/2026 (anonymisation, v1 consultation) `[guidance]`.
2. **Roles.** Controller, joint controllers (Art. 26 - typical in research consortia), processor (Art. 28).
   EDPB Guidelines 07/2020; IP RS guidance on processors (pogodbena obdelava) `[guidance]`.
3. **Legal basis.** Art. 6; for special categories Art. 9 (research: Art. 9(2)(j) with Member State law).
   Consent (Art. 7, EDPB 05/2020) vs. public task vs. legitimate interest (EDPB 1/2024).
4. **Research regime.**
   - GDPR Art. 5(1)(b) and (e) research presumptions, Art. 89 safeguards and derogations.
   - **ZVOP-2 68. člen** - processing for research purposes (scientific, historical, statistical).
   - **ZVOP-2 69. člen** - conditions for further processing for research, incl. special categories, and
     what research organisations may request from other controllers. Read the full article; it has
     several paragraphs with conditions and contents of the request.
   - EDPB Guidelines 1/2026 on scientific research (v1, consultation) `[guidance]`.
5. **Transparency and rights.** Arts 12-22; Art. 14(5)(b) for research where informing is impossible or
   disproportionate; Art. 22 for automated decisions.
6. **DPIA.** Art. 35; IP RS DPIA guidelines and list; EDPB DPIA template 2026 (v1) in `resources/`.
7. **Security and privacy by design.** Arts 25, 32; EDPB 4/2019.
8. **Transfers outside EEA.** Chapter V; EDPB 05/2021 and Recommendations 01/2020; IP RS transfer guidance.
   Cloud and LLM APIs hosted outside the EEA are transfers.
9. **AI models.** EDPB Opinion 28/2024 (anonymity of models, legitimate interest, unlawfully processed
   training data); EDPB Guidelines 03/2026 on web scraping for generative AI (v1); EDPB LLM risk report.
   For bias detection in high-risk AI see AI Act Art. 4a (in `eu-ai-act`).
10. **Cookies / device access** in a product: ePrivacy Art. 5(3) via ZEKom-2; IP RS cookie guidelines 2023.
11. **Health data:** check ZPacP, ZZPPZ and the EHDS Regulation `32025R0327`.
12. **Constitution:** URS 38. člen (data protection) - ZVOP-2 implements it; relevant for public bodies.

## Output

Produce a short data-flow table (data -> source -> purpose -> legal basis -> recipients -> transfer ->
retention) and flag items for the DPO. Do not draft consent texts or DPIAs as final documents; mark them
as drafts for DPO review.
