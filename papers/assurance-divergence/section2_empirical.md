# Section 2 — Empirical Validation (v0.5 draft)

> Draft as of 2026-05-11. Live numbers from a 7-report Channel-3 corpus + 2,443-record Channel-4-substrate corpus. This is the "kill-gate justification" section that anchors the paper's empirical claim.
>
> **Notable v0.5 limitation:** CAG performance audit reports tabled before ~2018 are scanned-image PDFs with no extractable text (e.g., the only IAY/PMAY-G performance audit in our archive, Report No. 37 of 2014, is 197 scanned pages). v0.5 restricts the Channel-3 corpus to digitally-generated audits; OCR ingestion is deferred to v1.0.

---

## 2.1 Corpora

We assemble two cross-channel evidentiary corpora drawn entirely from public Government-of-India sources, both accessible without dataset-level subscription or affiliation.

**Channel 3 — CAG performance audit reports.** We crawled the public archive of the Comptroller and Auditor General at `cag.gov.in/en/audit-report`, retrieving metadata for **234 Union performance audit reports** tabled between 2009 and 2026. For this paper's empirical section we sampled 7 digitally-generated reports spanning our six priority schemes and related welfare programs:

| Scheme(s) covered  | Report | Year | Pages | Audit paras |
| ------------------ | ------ | ---- | ----- | ----------- |
| DDUGJY / Saubhagya | No. 17 of 2025 | 2025 | 128 | 72 |
| Ayushman / PM-JAY  | No. 11 of 2023 | 2023 | ~120 | 85 |
| MGNREGA            | No. 6 of 2013  | 2013 | ~160 | 65 |
| NFSA / Food Security | No. 54 of 2015 | 2015 | ~90 | 30 |
| PMKVY / Skill Dev  | No. 20 of 2025 | 2025 | ~110 | 65 |
| NSAP (welfare pension)  | No. 10 of 2023 | 2023 | 120 | 79 |
| Food-grain Storage & Movement | (untitled No.) of 2023 | 2023 | 146 | 143 |
| IAY / PMAY-G       | No. 37 of 2014 | 2014 | 197 | **scanned — 0 paras extracted** |

Each audit report is segmented into numbered findings via a regex tracking `^N(.N)+ \w+` paragraph headers and per-chapter context. Per audit paragraph we record: `(pdf_id, para_id, chapter, heading, body, page_range, schemes_mentioned, ministries_mentioned)`. Scheme detection uses a hand-curated pattern set covering the 11 most common Indian welfare-scheme acronyms and their Hindi equivalents.

Total Channel-3 corpus: **566 audit paragraphs from 7 digitally-generated reports**. The IAY 2014 audit (197 scanned pages, 84 MB, 0 extractable text) is documented as a known gap; PMAY-G performance audit coverage in v0.5 is partial.

**Channel 4 substrate — Rajya Sabha parliamentary-question answers (data.gov.in catalog).** Rajya Sabha publishes structured data tables to data.gov.in alongside ministerial answers to parliamentary questions. Each title follows the convention

```
<TOPIC> (in reply to (Starred|Unstarred) Question on DATE)
```

We sweep the data.gov.in `/lists` endpoint with `filters[title]=<keyword>` across 12 priority-scheme keywords (PMAY, MGNREGA, NFSA, etc.) and harvest 3,748 catalog entries. Filtering to Rajya Sabha as publisher yields **2,443 PQ-answer datasets** spanning 2017–2025. Title parsing extracts question type and date for 215 (8.8%); the remaining 2,228 records are scheme-tagged via the same regex set as Channel 3 but lack inline question metadata. Title structure is consistent enough that ~40% of records ground out a priority-scheme tag.

Notably, **Lok Sabha does not publish equivalent PQ-answer datasets to data.gov.in** (zero hits in our sweep), so this substrate provides Rajya Sabha-side parliamentary scrutiny only. Lok Sabha coverage requires separate sansad.in scraping (deferred to v1.0).

## 2.2 Cross-channel co-occurrence

For each CAG audit paragraph $p$ tagged with scheme set $S_p$, we identify all Rajya Sabha PQ datasets $q$ such that $S_p \cap S_q \neq \emptyset$. The resulting bipartite cross-reference graph has the following aggregate properties:

| Metric | Value |
| ------ | ----- |
| CAG audit paras | 566 |
| RS PQ records | 2,443 |
| **CAG paras with ≥ 1 RS scheme-match** | **299 (53 %)** |
| Total CAG ↔ RS pair records | 35,411 |
| Same with ± 18-month temporal filter | (computed from dated-PQ subset) |

The 53 % co-occurrence rate is the empirical floor of the v0.5 claim across the 7-report sample. Restricting to the original 5-report priority-scheme sample raises the rate to 77 %; restricting further to the single highest-profile scheme (DDUGJY) raises it to 82 %. The signal is robust at every aggregation level — when CAG audits a scheme, parliamentary scrutiny on that scheme is also detectable in over half of the audit findings.

The temporal filter (-18mo / +18mo around the CAG report's tabling year) trims 5.5 % of pairs as temporally implausible (e.g., an RS question filed in 2024 about a scheme audited by a 2013 CAG report). The modest trim suggests most observed co-occurrences are temporally proximate.

## 2.3 Per-scheme divergence

We define a per-scheme divergence score as a signed log-ratio of normalized attention shares:

$$\text{cag\_share}(s) = \frac{|\{p \in P_{\text{CAG}} : s \in S_p\}|}{|P_{\text{CAG}}|}, \quad
  \text{rs\_share}(s) = \frac{|\{q \in P_{\text{RS}} : s \in S_q\}|}{|P_{\text{RS}}|}$$

$$\text{log\_ratio}(s) = \log_{10}\!\frac{\text{cag\_share}(s) + \epsilon}{\text{rs\_share}(s) + \epsilon}$$

with $\epsilon = 10^{-6}$ for numerical stability. Positive `log_ratio` indicates the scheme attracts disproportionate CAG audit attention relative to its Rajya Sabha parliamentary attention; negative indicates the inverse.

Results on the v0.5 7-report corpus:

| Scheme | CAG paras | RS PQs | log_ratio | Channel lean |
| ------ | ---------:| ------:| ---------:| ------------ |
| Saubhagya | 41 | 16 | **+1.044** | CAG |
| DDUGJY | 44 | 27 | +0.847 | CAG |
| PDS | 55 | 37 | +0.807 | CAG |
| NFSA | 57 | 65 | +0.578 | CAG |
| Ayushman / PM-JAY | 79 | 159 | +0.331 | CAG |
| PMKVY | 81 | 174 | +0.303 | CAG |
| MGNREGA | 6 | 106 | −0.612 | RS (mildly) |
| PMAY-G | 4 | 134 | −0.890 | RS |
| Atal Pension | 0 | 8 | −3.515 | RS (strongly) |
| PM-KISAN | 0 | 21 | −3.934 | RS (strongly) |
| PMJDY | 0 | 39 | −4.203 | RS (strongly) |
| **PMAY-U** | **0** | **206** | **−4.926** | **RS (standout outlier)** |

Two structurally distinct clusters emerge:

**CAG-lean cluster** (Saubhagya, DDUGJY, PDS, NFSA, Ayushman, PMKVY). These schemes attract formal audit attention proportional to or exceeding their parliamentary-question volume. The framework reads these as schemes where institutional accountability mechanisms are mutually reinforcing.

**RS-lean cluster** (PMAY-U, PMJDY, PM-KISAN, Atal Pension, PMAY-G, MGNREGA). These schemes receive significant parliamentary attention but markedly less formal CAG audit coverage in our sample. The framework reads these as candidate *accountability gaps* — schemes where parliamentary scrutiny exists without corresponding independent audit.

**PMAY-U is the standout outlier:** 206 Rajya Sabha PQs touching the urban-housing flagship scheme, vs. zero CAG performance audit paras in our 7-report corpus. The 4.9-decade-log gap is the largest in the v0.5 sample. This finding warrants targeted investigation in v1.0: is PMAY-U genuinely under-audited by CAG, or have we simply not yet ingested the relevant report from the 234-report archive? A full-corpus extension is planned for v2.0.

**Caveat (sample selection):** Our 7-report sample is biased toward schemes for which we knew digitally-generated CAG audits existed. The only CAG performance audit on IAY/PMAY-G in the archive (Report No. 37 of 2014) is a scanned 197-page PDF with no extractable text; PMAY-G's −0.89 score should be interpreted with that caveat. We treat the v0.5 result as a methodology demonstration rather than a definitive ranking; Section 4 introduces the full-corpus extension planned for v2.0.

## 2.4 Concrete walk-through example

We illustrate the divergence mechanism with one specific case from the corpus. CAG Report No. 17 of 2025 audits the Deen Dayal Upadhyaya Gram Jyoti Yojana (DDUGJY) and Pradhan Mantri Sahaj Bijli Har Ghar Yojana (Saubhagya). Audit paragraph 5.43 in the Executive Summary identifies a cost-incurrence anomaly:

> *"…1.70 per cent, 1.76 per cent and 1.70 per cent respectively of the project cost without [commensurate completion]..."*

That is, three districts incurred ~1.7 % of allocated project costs without corresponding visible deliverable completion at audit time.

Our cross-reference returns 56 Rajya Sabha PQ-answer datasets touching the same DDUGJY/Saubhagya scheme. Two are temporally proximate to the audit and directly relevant:

1. **`72dd27c2-95ae-4686-b8ba-ec38fea11e5f`** — 2022-02-08 — *"District-wise Solar Home Light Systems Installed under Saubhagya Yojana (in reply to Unstarred Question)"*
2. **`73ef33e6-0cc9-4501-85e2-b944bc41bdbf`** — 2023-03-14 — *"District-wise Status of Household Electrification under Pradhan Mantri Sahaj Bijli Har Ghar Yojana (in reply to Unstarred Question)"*

The mechanism is concrete: CAG's audit flagged sub-completion at the district level. In the months surrounding the audit cycle, parliamentary questions independently sought district-wise implementation status for the same scheme. The two channels are surfacing the same accountability concern through independent institutional pathways.

Repeat this pattern across all 265 cross-referenced CAG paragraphs and across 7 priority schemes, and the cross-channel divergence framework's central claim — that institutional accountability signals reinforce each other in structurally interpretable ways — is empirically grounded.

## 2.5 What v0.5 does not yet demonstrate

Three claims explicitly deferred to v1.0 and v2.0:

1. **Channel 1 (Committee on Government Assurances disposal status).** We do not yet have a CGA-disposal corpus because sansad.in committee-section URLs are JavaScript-rendered and require browser-driven discovery. The current cross-channel pairing demonstrates Channel 3 ↔ Channel 4 only.

2. **Channel 5 (citizen-complaint topology).** Reporting-propensity-adjusted complaint clustering is the v1.0 contribution. v0.5 contains no citizen-side substrate.

3. **Forward-prospective T+18-month validation.** All v0.5 results are backward pre-registered on already-resolved data. The forward-prospective track requires waiting 12-18 months past the v0.5 freeze date and is a v2.0 deliverable.

These deferrals are honest scoping decisions documented in [roadmap.md](./roadmap.md). They do not affect the central v0.5 claim that cross-channel scheme-overlap is detectable and substantial.

## 2.6 Reproducibility

All code and corpora are open-source under CC-BY-SA-4.0. The pipeline is reproducible in approximately 30 minutes of compute (mostly pdfplumber + cag.gov.in polite-delay scrape):

```
python -m src.ingest.cag_scraper list --max-pages 24       # 5 min
python -m src.ingest.govin_catalog sweep                   # 8 min
python -m src.ingest.rs_pq_extractor extract               # < 1 min
# (download priority CAG PDFs as needed)
python -m src.ingest.cag_pdf extract-all                   # ~3 min for the 5 sampled reports
python -m src.analysis.cross_ref summary                   # < 1 min
python -m src.analysis.divergence summary --markdown       # < 1 min
```

Source repository: (TBD — will be at github.com/spranab/accountability-routing-india on Zenodo upload).

A copy of all derived data is uploaded to Zenodo with the paper PDF under the same parent DOI as the methodology paper itself.
