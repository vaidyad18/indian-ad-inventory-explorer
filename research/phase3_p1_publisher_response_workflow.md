# Phase 3 - Publisher response tracker

**Created:** 16 December 2026  
**Purpose:** Capture real publisher responses to the P1 outreach pack without treating unanswered enquiries, marketing claims or third-party estimates as confirmed evidence.

## Current state

- Eleven P1 publisher/property rows are preloaded.
- All contact statuses are **not_sent** and response statuses are **not_contacted**.
- No publisher response, quote, media kit or availability confirmation has been fabricated.
- Blank fields are intentionally left for actual correspondence and documents.

## Workflow

1. Send the tailored first-contact request from `research/phase3_p1_publisher_outreach_pack.md`.
2. Record the date, contact person and exact contact route used.
3. On receipt, save the original email and attachments. Record file name, version/date and evidence link.
4. Enter audience metrics with source, reporting period, geography, property/device scope and deduplication definition.
5. Record monthly ad impressions separately from users/reach. Mark forecasts separately from delivered historical impressions.
6. Record each quote with rate model, currency, gross/net basis, taxes, minimum spend, validity, format and targeting.
7. For programmatic inventory, capture publisher ads.txt/app-ads.txt, seller account IDs, sellers.json match and a representative bid-request schain. A URL alone does not complete this check.
8. Review delivery quality: viewability or video completion, IVT filtration, frequency, reporting granularity and make-good terms.
9. Update qualification status only after the relevant evidence is received and checked.

## Allowed status values

- Contact status: `not_sent`, `sent`, `follow_up_due`, `closed_no_response`, `referred`.
- Response status: `not_contacted`, `awaiting_response`, `received_partial`, `received_complete`, `declined`.
- Qualification status: `not_assessed`, `evidence_incomplete`, `commercially_qualified_direct`, `commercially_qualified_programmatic`, `not_qualified`.

## Evidence handling

- Preserve original publisher emails and attachments; do not overwrite source documents.
- Distinguish publisher-issued claims from independent measurement and buyer-side calculations.
- Do not infer MAU from downloads, ad impressions from audience size, or guaranteed delivery from a rate card.
- Do not mark seller authorization verified until seller IDs are reconciled with the relevant sellers.json and the actual supply path is checked.
- Do not mark any property commercially qualified solely because a sales contact responds.

## Files

- `data/phase3_p1_publisher_response_tracker.csv`: one row per P1 property, with fields for outreach, audience, inventory, commercials, supply chain and delivery quality.
- `research/phase3_p1_publisher_outreach_pack.md`: contact routes, reusable email and property-specific questions.
- `data/phase3_commercial_qualification_matrix.csv`: current buyer-side priority and disposition.
