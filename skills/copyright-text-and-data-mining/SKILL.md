---
name: copyright-text-and-data-mining
description: Copyright and database rights for collecting and using training data and for AI outputs - text and data mining exceptions (DSM Directive Arts 3-4, Slovenian ZASP 57.a and 57.b), machine-readable opt-outs, database sui generis right, licences, AI Act Art. 53 copyright policy and training-content summary for GPAI models, provenance documentation. Applies when scraping or downloading corpora, training or fine-tuning models, releasing datasets, or the user mentions copyright, avtorske pravice, TDM, rudarjenje, robots.txt opt-out, licence, dataset release. NOT for personal data in the corpus (use gdpr-research-data).
metadata:
  version: "1"
  jurisdiction: EU, SI
  sources_checked: "2026-11-26"
---

# Copyright and text and data mining

Read bundled base documents first with `search_local_documents` and `read_local_document`.
Use the online steps below for missing documents or explicit current-validity checks. A saved copy
is a snapshot: cite its version and label current validity `[not verified]` unless checked online.
For live EU checks pass `source="online"` to `eurlex_lookup` / `eurlex_get_text`.

Load `legal-research-method` first. Acts: DSM Directive `32019L0790`; InfoSoc `32001L0029`;
Database Directive `31996L0009`; ZASP `ZAKO403`.

## Two exceptions, different conditions

| | Research TDM | General TDM |
| --- | --- | --- |
| EU | DSM Art. 3 | DSM Art. 4 |
| SI | **ZASP 57.b člen** (for scientific research) | **ZASP 57.a člen** |
| Who | Research organisations and cultural heritage institutions | Anyone |
| Lawful access needed | Yes | Yes |
| Rightholder opt-out | Not possible | Possible (machine-readable for online content) |
| Keeping copies | For research, incl. verification of results, with security | As long as necessary for TDM |

Read both articles with `pisrs_get_text(..., article="57.a")` / `"57.b"` - ZASP 57.b also covers how long
copies may be kept and how they must be secured.

## Steps

1. Identify the content and the access route (licence, open access, web scraping, API terms).
2. Decide which exception applies. A spin-off or commercial partner cannot rely on the research
   exception; work done in a public-private partnership needs a careful look at DSM recital 11-12 and
   ZASP 57.b `[interpretation]`.
3. For Art. 4 / 57.a: check opt-outs (robots.txt, TDM-Reservation protocol, terms of service) at the time
   of collection and log them.
4. Database right: substantial extraction from a database can infringe the sui generis right even where
   the content is not protected.
5. Contract overrides: check licence terms - DSM Art. 7(1) makes contract terms contrary to Arts 3 (and
   others) unenforceable, but not Art. 4.
6. GPAI providers (AI Act Art. 53(1)(c)-(d)): copyright policy honouring opt-outs, and the public
   training-content summary (Commission template). See the GPAI Code of Practice copyright chapter.
7. Outputs: whether AI output is protected, and whether it reproduces training works, depends on the
   facts; flag for legal review.
8. Trade secrets (ZPosS `ZAKO7758`) when the data comes from industry partners.

## Deliverable

A provenance table: source, licence/terms, exception relied on, opt-out check (date, method), retention,
who may use the resulting model. This is the evidence the AI Act copyright policy needs.
