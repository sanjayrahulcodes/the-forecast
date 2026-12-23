# Academy held-out winner audit
Checked 22 December 2026 against the Academy ceremony archive. This verifies Best Picture winner labels and ceremony dates only, not every nomination or feature availability date.
| Ceremony | Date | Winner | Primary source |
|---|---|---|---|
| 2021 | 2021-04-25 | Nomadland | https://www.oscars.org/oscars/ceremonies/2021 |
| 2022 | 2022-03-27 | CODA | https://www.oscars.org/oscars/ceremonies/2022 |
| 2023 | 2023-03-12 | Everything Everywhere All at Once | https://www.oscars.org/oscars/ceremonies/2023 |
| 2024 | 2024-03-10 | Oppenheimer | https://www.oscars.org/oscars/ceremonies/2024 |
| 2025 | 2025-03-02 | Anora | https://www.oscars.org/oscars/ceremonies/2025 |
| 2026 | 2026-03-15 | One Battle after Another | https://www.oscars.org/oscars/ceremonies/2026 |
Outstanding: verify all historical nominee features, their announcement dates, precursor records and entity matches against primary sources before treating the dataset as fully audited.
## 2027 Golden Globes: top-five snapshot check (22 December 2026)
Official source: https://goldenglobes.com/nominations/2027/ . The downloaded page is `sources/globes/2027_nominations.html`. `sources/globes/audit_top5.py` extracts linked film titles and award headings from that snapshot (BeautifulSoup 4.14.3); `top5_extracted.txt` contains the output.
The five ranking leaders' total nominations and category-level features were compared with `forecast_2027.csv`: La bola negra 7, The Invite 7, Wild Horse Nine 5, The Debut 6, The Odyssey 9. They agree with the extracted official category entries. This is a limited spot check, not validation of the remaining contenders, historical rows, film identity matching or model accuracy. The forecast was not regenerated or edited.
Snapshot SHA-256: 3646C5B0F1B9B73D53BEF31CC53837C168053FC43A8F9D7195EEF81994895352
## 2027 film-linked title and category diagnostic (2026-12-22)
Run from the project root: python sources/globes/audit_2027.py
The saved Golden Globes snapshot yielded 39 matching normalized titles and
matching total and mapped category counts. No extracted film-linked title
was extra. The audit strips the official "(2026 film)" suffix.
This does not verify IMDb identity, unlinked nominations, source completeness,
historical records, availability dates, or model calibration.
Two audit tests passed, including rejection of a changed total in a temporary copy.
The model and forecast are unchanged.
## 2026 nominee feature audit
Source: Academy 98th ceremony page, https://www.oscars.org/oscars/ceremonies/2026, browser-saved as sources/academy/2026_browser.html on 2026-12-22. Direct PowerShell download was denied; the browser snapshot is the evidence used.
`python sources/academy/audit_2026.py` compares the 10 Best Picture titles, winner and the five aggregate model inputs (total nominations, directing, editing, writing and acting counts) with the snapshot. The current data passed. Song and international-feature fields use different page conventions; the script checks and maps I Lied To You to Sinners, Norway to Sentimental Value, and Brazil to The Secret Agent within individual honoree entries. These are explicitly scoped exceptions, not a general parser.
This checks aggregate counts by title for 2026 only, not individual identities, IMDb IDs, availability dates, historical feature rows or post-ceremony revisions. The snapshot is a current browser save, not independent proof of what was visible at a past forecast cutoff. Tests reject an altered count and a missing nominee. Other years and precursor features still require verification.
2026 Academy browser snapshot SHA-256: EFB5F94A7DF899DA227394EB43F82C8178D085B7D3FCA5B0CC091E5CEA95366A

## Secondary PGA leads (not model input)

The source-specific extractor in sources/fckg/extract_pga_leads.py preserves 32 secondary winner records for film years 1996-2025 in pga_winner_leads.csv. Proposed ceremony year is film year plus one, not verified. It flags two 2014 Birdman records with the same film-year key and different source labels/nomination URIs; they are not silently merged. Identity, timing and primary-source coverage remain unverified. These leads are not model inputs. This regex is tailored to the saved snapshot, not a general RDF parser.
Manual title-only spot check: the six extracted leads with proposed ceremony years 2021-2026 agree with the film titles in sources/pga/winner_audit.csv. That inventory links official sources. This checks neither film identifiers nor earlier years and does not establish exact historical availability; the leads remain excluded from modeling.

2015: Deadline reports Birdman won the PGA theatrical award on Jan 24: https://deadline.com/2015/01/producers-guild-awards-winners-2015-pga-award-winner-list-1201357307/. Secondary check only; FCKG leads remain unverified and excluded.
