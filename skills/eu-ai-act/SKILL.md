---
name: eu-ai-act
description: Applies the EU AI Act (Regulation (EU) 2024/1689, as amended by the Digital Omnibus on AI, Regulation (EU) 2026/1744) to a concrete AI system or model - scope and research exemption, role (provider/deployer), prohibited practices, high-risk classification (Annex I / Annex III), transparency (Art. 50), GPAI models, timeline, and the Slovenian implementing act ZIUDHPUI (AKOS and other supervisors). Applies when building, training, releasing, deploying or reviewing AI in the EU, or when the user mentions AI Act, Akt o UI, high-risk, Annex III, Art. 50, GPAI, deepfake labelling, AI literacy or AKOS. NOT for personal-data questions on their own (use gdpr-research-data) or copyright of training data (use copyright-text-and-data-mining).
metadata:
  version: "1"
  jurisdiction: EU, SI
  sources_checked: "2026-11-26"
---

# EU AI Act

Read bundled base documents first with `search_local_documents` and `read_local_document`.
Use the online steps below for missing documents or explicit current-validity checks. A saved copy
is a snapshot: cite its version and label current validity `[not verified]` unless checked online.
For live EU checks pass `source="online"` to `eurlex_lookup` / `eurlex_get_text`.

Load `legal-research-method` first if you have not. Read `references/timeline.md` before saying
anything about dates: the Digital Omnibus on AI moved several deadlines.

Base act `32024R1689`; amending act `32026R1744`; latest consolidated version checked:
`02024R1689-20260727`. Run `eurlex_lookup("32024R1689")` to see whether there is a newer one.

## Decision path

Work through these in order and cite the article you read at each step.

1. **Is it an AI system or a GPAI model?** Art. 3(1) and 3(63). Commission Guidelines on the AI system
   definition C(2025) 5053 help with borderline cases `[guidance]`.
2. **Is it in scope?** Art. 2. Key exclusions for a research institute:
   - Art. 2(6): systems or models, including their output, *specifically developed and put into service
     for the sole purpose of scientific research and development*. A system that is also offered to
     customers, a spin-off or the public is no longer "sole purpose".
   - The paragraph of Art. 2 on research, testing and development activity before placing on the market
     or putting into service; testing in real-world conditions is not covered by that exclusion.
   - Military/defence/national security; purely personal non-professional use.
3. **What is the user's role?** Provider, deployer, importer, distributor, product manufacturer, authorised
   representative (Art. 3(3)-(8), Art. 25 on becoming a provider by rebranding or substantial modification).
   AKOS explainers of 19 and 20 Oct 2026 on provider vs. deployer are good worked examples `[guidance]`.
4. **Prohibited?** Art. 5, including the two prohibitions added by the Omnibus (non-consensual intimate
   imagery, child sexual abuse material) that apply from 2 Dec 2026. Commission Guidelines on prohibited
   practices `[guidance]`.
5. **High-risk?** Art. 6 with Annex I (product legislation; the Omnibus moved the Machinery Directive from
   Section A to Section B) and Annex III (use cases). Check the Art. 6(3) derogation and its documentation
   duty. High-risk obligations: Arts 8-27, incl. Art. 4a (new) for processing special-category data for
   bias detection.
6. **Transparency?** Art. 50(1)-(4): interaction disclosure, machine-readable marking of synthetic content,
   emotion recognition/biometric categorisation notice, deepfake and public-interest text labelling.
   Commission Art. 50 guidelines and the Code of Practice on transparency of AI-generated content.
7. **GPAI model?** Arts 51-56; Code of Practice chapters (transparency, copyright, safety and security),
   Model Documentation Form, training-content summary template (Art. 53(1)(d)). Open-source exemptions in
   Art. 53(2) do not apply to models with systemic risk.
8. **Always:** AI literacy, Art. 4.
9. **Slovenian layer:** read `references/si-implementation.md`.

## Local material

The repo's `resources/` folder holds PDFs/markdown of the texts and guidance (see `resources/INDEX.md`),
including the AKOS FAQ in Slovenian. Use them for orientation; cite the CELLAR/PISRS text you retrieved.

## Typical research-to-market questions

- *We trained a model in a project and now a spin-off wants to sell it.* Art. 2(6) stops applying when the
  model is placed on the market; the spin-off (or whoever places it on the market under its name) becomes
  provider. Check GPAI obligations if it is a general-purpose model, and Art. 50 if it generates content.
- *We publish model weights on Hugging Face.* Placing on the market can include free distribution;
  check Art. 3(9)-(10), Art. 53(2) open-source exemption and its limits.
- *We use a third-party LLM in an internal tool.* Usually deployer; check Art. 4, Art. 26 if high-risk,
  Art. 50(3)-(4).

Close with what must be decided by the legal office (e.g. role allocation in consortium agreements).
