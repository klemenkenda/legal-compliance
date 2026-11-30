# Slovenian implementation: ZIUDHPUI

Zakon o izvajanju uredbe (EU) o določitvi harmoniziranih pravil o umetni inteligenci (ZIUDHPUI),
Ur. l. RS 85/25, PISRS `ZAKO9225`. Checked against the PISRS text on 2026-11-26; run
`pisrs_get_act("ZAKO9225")` for amendments.

## Authorities

- **Market surveillance authorities (6. člen):** AKOS (Agencija za komunikacijska omrežja in storitve RS),
  Informacijski pooblaščenec, Banka Slovenije, Agencija za zavarovalni nadzor, Tržni inšpektorat RS.
  Later articles split competence by Annex I / Annex III area - read them for the specific use case.
- **Single point of contact (7. člen):** AKOS (AI Act Art. 70(2)).
- AKOS also runs the contact point for SMEs/start-ups, awareness, and the **AI regulatory sandbox**
  (call for sandbox areas published 12 Jun 2026, deadline 30 Sep 2026; forms in
  `resources/slovenian_guidance/03_akos_ai_regulatory_sandbox/`).
- Per AKOS, it supervises high-risk systems in Annex I Section A products and the Annex III areas of
  critical infrastructure, employment/workers management, public-authority eligibility for essential
  benefits and services, and emergency call triage; plus Art. 50 transparency `[guidance]`.

## How to answer "who supervises X in Slovenia"

1. Classify the system (Annex I item or Annex III point).
2. `pisrs_get_text(<latest NPB id of ZAKO9225>, article="...")` for the competence article.
3. Name the authority and the article; mention that authorities consult each other and the
   Information Commissioner where personal data is involved.

## Useful AKOS explainers (Slovenian, in resources/)

- FAQ set `04_akos_ai_act_faq/` - general, AI systems, prohibited practices, high-risk, other systems,
  supervision, Digital Omnibus, transparency.
- `05_akos_ai_act_explainers/` - Art. 50(1)-(4), provider and deployer definitions, deepfakes, EN 18286
  harmonised standard, Slovenian icons for labelling AI-generated content, FRIA template consultation.
