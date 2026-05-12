# Accountability Routing

**A Symptom-Checker Framework for Indian Public-Service Delivery.**

A reproducible, open-source measurement framework that treats Indian public-service-delivery failures as *population-scale symptoms* rather than as legal diagnoses. The framework measures complaint-like traces, institutional attention, and cross-channel divergence across India's accountability machinery — Comptroller and Auditor General performance audits, Rajya Sabha parliamentary questions, ministry self-reports, Committee on Government Assurances disposal data, and citizen complaints — then routes anomalous patterns toward the constitutional or statutory specialist best positioned to investigate them.

**It does not declare corruption.** It routes patterns to specialists. The output language is locked at *"this pattern warrants investigation by channel X,"* never *"this is corruption."*

This repository accompanies the Zenodo paper:

> Sarkar, P. (May 2026). *Accountability Routing: A Symptom-Checker Framework for Indian Public-Service Delivery — A v0.5 backward pre-registered baseline using CAG performance audits and Rajya Sabha parliamentary-question metadata.* Zenodo. ORCID: 0009-0009-8683-1481.

**Concept DOI:** [10.5281/zenodo.20131026](https://doi.org/10.5281/zenodo.20131026) (series-level — always resolves to the latest version)

**v0.5 version DOI:** [10.5281/zenodo.20131083](https://doi.org/10.5281/zenodo.20131083)

## What v0.5 implements

| #   | Channel                                            | v0.5 status         |
| --- | -------------------------------------------------- | ------------------- |
| 1   | Committee on Government Assurances disposal        | Deferred to v1.0    |
| 2   | PIB releases + ministry annual reports             | Deferred to v1.0    |
| 3   | CAG performance audits + PAC reports               | **Implemented**     |
| 4   | Follow-up parliamentary questions (Rajya Sabha)    | **Implemented** (via data.gov.in catalog) |
| 5   | Citizen-complaint topology                         | Deferred to v2.0    |

Empirical baseline reported in the paper (and reproducible from this repo):

- 234 CAG performance audit reports indexed (2009–2026)
- 566 audit paragraphs extracted from a deliberately limited seven-report v0.5 sample
- 2,443 Rajya Sabha PQ-answer datasets harvested across 12 priority-scheme keywords
- 32,722 CAG ↔ Rajya Sabha pair records
- 53% paragraph-level match rate, stratifying to 82% on the DDUGJY-anchored single-report slice
- Per-scheme divergence: CAG-leaning cluster (Saubhagya, DDUGJY, PDS, NFSA, Ayushman, PMKVY) and Rajya Sabha-leaning cluster (MGNREGA, PMAY-G, PM-KISAN, Atal Pension, PMJDY, PMAY-U) with PMAY-U as the standout outlier

## Repository layout

```
src/
  ingest/
    cag_scraper.py        — CAG performance audit listing + PDF download
    cag_pdf.py            — PDF text extraction + audit-paragraph segmentation
    govin_client.py       — data.gov.in API client (.env-based key)
    govin_catalog.py      — Catalog sweep across priority-scheme keywords
    rs_pq_extractor.py    — Rajya Sabha PQ metadata extraction
  analysis/
    cross_ref.py          — Cross-channel pair generation + temporal-window filter
    divergence.py         — Per-scheme log-ratio divergence
data/
  raw/cag/listing.jsonl   — 234 CAG report metadata records (raw PDFs gitignored — recoverable from cag.gov.in)
  raw/govin/catalog.jsonl — 3,748 priority-scheme catalog records from data.gov.in
  raw/govin/catalog.md    — same, organized by publishing org
  processed/cag/*.jsonl   — 7 audit-paragraph JSONL files (566 paras)
  processed/govin/        — 2,443-record Rajya Sabha PQ corpus
  processed/cross_ref/    — Pair records
  processed/divergence/   — Per-scheme divergence table (jsonl + md)
papers/assurance-divergence/
  paper.md                — Paper source (Markdown)
  paper.pdf               — Rendered paper (21 pages)
  pre-registration.md     — Backward pre-registration commitments
  escalation-matrix.md    — Illustrative routing table (v1.0 will validate)
  roadmap.md              — v0.5 → v1.0 → v2.0 release plan
  section2_empirical.md   — Early draft of Section 2 (superseded by paper.md)
  v0.5-scope.md           — Locked v0.5 scope
  week-1-checklist.md     — Internal validation log
.env.example              — Template for GOV_IN_API_KEY
```

## Quick start

Python 3.10+ required (developed on 3.13).

```bash
git clone https://github.com/spranab/accountability-routing-india.git
cd accountability-routing-india
pip install requests beautifulsoup4 pdfplumber

# Optionally set up a data.gov.in API key (free at https://data.gov.in)
cp .env.example .env
# edit .env and add GOV_IN_API_KEY=<your_key>

# Reproduce v0.5 results (≈30 minutes end-to-end)
python -m src.ingest.cag_scraper list --max-pages 24 -v   # 234-report listing
python -m src.ingest.govin_catalog sweep --markdown        # 3,748 catalog records
python -m src.ingest.rs_pq_extractor extract               # Rajya Sabha PQ corpus
# Download priority-scheme CAG reports (IDs from the listing) — see paper Section 8
python -m src.ingest.cag_pdf extract-all                   # paragraph extraction
python -m src.analysis.cross_ref summary                   # cross-channel pairs
python -m src.analysis.divergence summary --markdown       # per-scheme divergence
```

## Roadmap

This is **v0.5** in a planned v0.5 → v1.0 → v2.0 series:

- **v0.5** (this release) — 4-channel target architecture with 2 channels implemented; backward pre-registration on resolved 2009–2026 CAG performance audit data
- **v1.0** (Q4 2026) — Channels 1 + 2 (Committee on Government Assurances disposal; PIB / ministry self-reporting); OCR ingestion of pre-2018 scanned CAG reports; data.gov.in resource-fetch beyond catalog metadata; expert-reviewed escalation matrix
- **v2.0** (2027–2028) — Channel 5 (citizen-complaint topology); prospective T+18 forum-action validation

See [`papers/assurance-divergence/roadmap.md`](papers/assurance-divergence/roadmap.md) for details.

## Limitations (in brief — see paper §10.4 for the full enumeration)

1. CAG performance audit reports tabled before ~2018 are scanned-image PDFs with no extractable text. OCR ingestion deferred to v1.0.
2. v0.5 implements 2 of 4 planned government channels (sansad.in JS-rendered nav blocked Channel 1; PIB returned 403 to my development IP for Channel 2).
3. Channel 5 (citizen complaints) deferred to v2.0.
4. Backward pre-registration is not prospective validation. Prospective T+18 evaluation is a v2.0 deliverable.
5. The escalation matrix is illustrative; expert legal-review validation deferred to v1.0.
6. The seven-report CAG sample is selection-biased toward schemes I knew CAG had audited.
7. A divergence outlier is a symptom, not a verdict. Only lawful institutions can investigate and adjudicate.

## License

CC-BY-SA-4.0. See [LICENSE](LICENSE).

The CC-BY-SA license enables downstream civic-tech reuse with attribution and share-alike. Reuse is welcomed; contribution back via Pull Requests is also welcomed.

## Contributing

Issues and PRs welcome. Contributions that fit the v1.0 roadmap (especially: OCR pipeline for pre-2018 CAG PDFs, sansad.in committee-section browser-driven scraper, escalation matrix expert review, scheme dictionary expansion) are particularly useful. Please open an Issue before substantial work so we can align on scope.

## Citation

```
@misc{sarkar2026accountability,
  author       = {Sarkar, Pranab},
  title        = {Accountability Routing: A Symptom-Checker Framework for Indian Public-Service Delivery},
  year         = {2026},
  month        = may,
  publisher    = {Zenodo},
  version      = {v0.5},
  doi          = {10.5281/zenodo.20131026},
  url          = {https://doi.org/10.5281/zenodo.20131026},
  orcid        = {0009-0009-8683-1481},
}
```

The concept DOI `10.5281/zenodo.20131026` is the permanent series-level citation; it always resolves to the latest published version (v0.5 → v1.0 → v2.0).

## Contact

Pranab Sarkar — ORCID [0009-0009-8683-1481](https://orcid.org/0009-0009-8683-1481).
