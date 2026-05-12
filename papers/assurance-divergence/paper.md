# Accountability Routing: A Symptom-Checker Framework for Indian Public-Service Delivery

*A v0.5 backward pre-registered baseline using CAG performance audits and Rajya Sabha parliamentary-question metadata*

Pranab Sarkar (ORCID: 0009-0009-8683-1481)

May 2026

## Abstract

I introduce Accountability Routing, a public-interest measurement framework that treats Indian public-service-delivery failures as population-scale symptoms rather than legal diagnoses. I do not declare corruption. I measure complaint-like traces, institutional attention, and cross-channel divergence, then route suspicious patterns toward the constitutional or statutory specialist best positioned to investigate them: the Comptroller and Auditor General, the Central Vigilance Commission, the Lokpal, the courts, the Central Bureau of Investigation, parliamentary standing committees, or other oversight bodies. In v0.5, I implement the empirical core as a backward pre-registration — a retrospective rule-freezing protocol — on resolved 2009–2026 Comptroller and Auditor General performance-audit data, paired with Rajya Sabha parliamentary-question metadata exposed through data.gov.in. I crawl the 234-report CAG performance-audit universe and run paragraph-level extraction on a deliberately limited seven-report v0.5 sample, yielding 566 audit paragraphs, paired with 2,443 Rajya Sabha question datasets across 12 priority-scheme keywords; together these produce 32,722 CAG↔Rajya Sabha pair records. I report that 299 of 566 paragraphs (53%) match at least one Rajya Sabha question on a shared scheme tag, with 82% matching on the DDUGJY-anchored single-report slice and 53% on the broader sample. I define a simple divergence score `log10(cag_share / rs_share)` and surface scheme-level outliers such as PMAY-U, where parliamentary attention appears without corresponding extracted CAG paragraphs in the sample. The seven-report sample is deliberately small and selection-biased toward schemes I knew CAG had audited; the v0.5 result is a methodology demonstration, not a definitive scheme-level ranking. The framework outputs *"this pattern warrants investigation by channel X,"* never *"this is corruption."* All code and derived artifacts are open-source under CC-BY-SA-4.0, and the pipeline reproduces from a clean checkout in under thirty minutes.


# 1. Introduction

Indian public-service delivery generates a constant stream of weak signals. Audit paragraphs surface delivery shortfalls years after the fact. Parliamentary questions surface political salience without resolving it. Press releases assert success. Committee reports record promises made and disposed of. Citizen grievance portals collect millions of complaints with uneven follow-through. Each of these is a partial view of the same delivery surface.

No single institution sees all of it. CAG audits a fraction of central schemes on a multi-year cycle. Parliament's question hours surface the issues that MPs find politically salient that day. The Press Information Bureau publishes what ministries want to publish. The Committee on Government Assurances tracks specific promises made on the parliament floor. Citizens complain when they have the resources, language, and willingness to navigate a grievance portal.

The accountability question — *"is this scheme being delivered as promised?"* — does not have a single observer who can answer it. It has many partial observers, each reporting on its slice, each with its own attention bias.

## 1.1 Public-service failure as observable symptom

This paper takes a different stance from most accountability-tech work. I do not try to detect corruption. I do not try to predict scheme failure. I do not try to assign blame.

I observe that the partial observers — CAG paragraphs, parliamentary questions, ministry self-reports, assurance disposal records, citizen complaints — produce *traces*. Traces are not findings. A CAG paragraph is the audit body's observation, not a court's verdict. A parliamentary question is an MP's concern, not proof of wrongdoing. A press release is a ministry's claim, not a citizen's experience. A complaint is one person's report, not a population statistic.

Each trace, taken alone, is a weak signal. But the *pattern across traces* tells you where attention is converging and where it is diverging. When CAG audits a scheme intensively and parliament also questions it intensively, that scheme is under joint scrutiny. When parliamentary attention is high but audit attention is silent, that asymmetry is itself a signal — possibly that audit has not yet looked, possibly that the political pressure has outpaced procedural review, possibly that the scheme is under-audited.

I borrow the language of medicine to describe this stance: the framework is a *symptom checker*, not a diagnostic tool.

## 1.2 Why corruption detection is the wrong claim for v0.5

A symptom checker that says "see a cardiologist" does not claim to know whether you have heart disease. It claims to recognize that your symptoms warrant cardiology's attention. The cardiologist diagnoses. The symptom checker triages.

Accountability Routing makes the same architectural commitment. The framework's outputs use one shape:

> *"Pattern P, observed at scale L, matches institutional signature S. Routing to forum F is recommended for investigation."*

The strings *"is corruption,"* *"is corrupt,"* *"engaged in corruption,"* *"committed wrongdoing,"* and similar do not appear. Findings of corruption are reserved for the lawful authorities that have the statutory mandate and procedural means to make them.

This is a self-imposed constraint, not a technical one. The code could be modified to make stronger claims. The design constraint reflects an epistemic position: at the data resolution this framework operates on, the available signals are routing-grade, not adjudication-grade. The right move is to route honestly to specialists who can adjudicate.

## 1.3 The symptom-checker metaphor

The metaphor structures the entire framework.

| Clinical                          | This paper                                                                                  |
| --------------------------------- | ------------------------------------------------------------------------------------------- |
| Symptom                           | Complaint pattern, channel divergence, spatial cluster                                      |
| Symptom checker                   | This framework                                                                              |
| Diagnosis                         | Reserved for constitutional and statutory authorities                                       |
| Specialist                        | CAG, CVC, Lokpal, courts, CBI, parliamentary standing committees                            |
| Triage                            | Mapping (pattern × scale × scheme × severity) → eligible forum                              |
| Acceptable false positives        | Symptom checkers err toward "see a doctor"; the cost of a clean referral is low             |
| Patient confidentiality           | Aggregation to (designation × geographic-unit × scheme × time-window); never employee-ID    |
| No DIY treatment                  | The framework does not prescribe action; it routes to the body authorized to act            |

The metaphor pre-empts the most common misreading of accountability-tech: that quantitative measurement of public records constitutes accusation. It does not. It constitutes a population-scale view of where to look more carefully.

## 1.4 What v0.5 implements and defers

The full Accountability Routing architecture targets five government and citizen-side channels. v0.5 implements two of the government channels and defers the rest to v1.0 and v2.0.

| #   | Channel                                          | v0.5 status                       |
| --- | ------------------------------------------------ | --------------------------------- |
| 1   | Committee on Government Assurances disposal      | Deferred to v1.0                  |
| 2   | PIB releases + ministry annual reports           | Deferred to v1.0                  |
| 3   | CAG performance audits + PAC reports             | **Implemented**                   |
| 4   | Follow-up parliamentary questions (Rajya Sabha)  | **Implemented** (via data.gov.in) |
| 5   | Citizen-complaint topology                       | Deferred to v2.0                  |

The deferrals are not technical limitations of the framework. They reflect access constraints in the sandbox where this paper's empirical work was carried out: sansad.in's committee-section navigation is JavaScript-rendered and was not traversable from my development environment; pib.gov.in returned access-denied responses to my development IP range; data.gov.in's catalog metadata is publicly accessible but its resource-fetch endpoint requires per-dataset subscription that I did not obtain in time for the v0.5 freeze. None of these is permanent. All three are tracked in the v1.0 roadmap.

The empirical core of v0.5 — what this paper validates — is the **cross-channel measurement framework itself**, demonstrated on the two channels accessible from open infrastructure.

## 1.5 Paper roadmap

Section 2 surveys the Indian accountability landscape and positions this work alongside accountability theory, social-accountability literature, and the syndromic-surveillance analogy that motivates the symptom-checker framing. Section 3 describes the v0.5 system architecture, the data ingest pipeline, and the backward pre-registration protocol. Section 4 defines the core technical contribution — the cross-channel divergence score — formally. Section 5 describes the data and process lifecycle. Section 6 examines synchronization and divergence across the two implemented channels, including a concrete DDUGJY/Saubhagya walkthrough. Section 7 sketches the epidemiological-triage and forward-looking routing layer that v1.0 will validate. Section 8 reports the v0.5 evaluation. Section 9 documents implementation and reproducibility. Section 10 discusses limitations, applications, and the v1.0/v2.0 roadmap. Section 11 concludes with three explicit contributions.


# 2. Background and Related Work

## 2.1 Indian accountability channels

Indian public-service accountability is institutionally distributed. The Comptroller and Auditor General audits union and state expenditures under Articles 148–151 of the Constitution and publishes performance audits, financial audits, and compliance audits. The two houses of Parliament generate accountability through unstarred and starred questions, debates, committee reports including the Public Accounts Committee and Committee on Government Assurances, and ad-hoc parliamentary inquiries. The Central Vigilance Commission, established under the CVC Act 2003, handles vigilance complaints against central public servants. The Lokpal of India, operational since 2019 under the Lokpal and Lokayuktas Act 2013, handles corruption allegations against covered public functionaries. State Lokayuktas handle equivalent state-level cases. The Right to Information Act 2005 [Government of India, 2005] grants citizens statutory access to government records, with the Central Information Commission as the appellate authority.

Each body publishes its own records. The records have different cadences (CAG reports cycle on multi-year horizons; parliamentary questions cycle daily), different granularity (audit paragraphs vs. one-line questions), different access conventions (CAG PDFs are open; PIB is open but rate-limited; Lokpal orders are open but lightly indexed), and different incentives (audit seeks completeness; parliament seeks political salience; ministry communications seek favorable framing).

## 2.2 Public-service accountability as fragmented observation

The fragmentation is not a bug to be fixed. Different institutional roles produce different views, and that diversity is what allows triangulation. The problem is that the public — citizens, journalists, civil society — has no infrastructure for triangulating across these channels at scale.

Accountability theory has long noted this. [Bovens, 2007] frames accountability as a relationship between actor and forum; in India the relationship is many-to-many, with multiple forums each holding partial information about each actor. [Schedler, 1999] distinguishes answerability (the obligation to inform) from enforcement (the capacity to sanction); India has rich answerability infrastructure but weak cross-channel triangulation. [World Bank, 2004] introduced the long-route / short-route framing — long route via electoral accountability, short route via direct citizen-to-provider feedback. Cross-channel divergence is a measurement layer that helps citizens, journalists, and oversight bodies navigate both routes.

Indian-context empirical work has documented specific accountability mechanisms. [Jenkins and Goetz, 1999] examined the political economy of audit and oversight in India. [Besley and Burgess, 2002] showed that newspaper circulation correlates with government responsiveness to local needs. [Pritchett, 2009] characterized the broader state-capacity problem as "flailing" — strong head, weak limbs — in which the central will to implement is real but transmission to the field is uneven. [Olken, 2007] demonstrated empirically that monitoring affects corruption in Indonesian public works, illustrating both the power and the limits of detection. [Ferraz and Finan, 2008] showed that publicly disclosed audit findings affect Brazilian electoral outcomes, illustrating that audit information is consumed politically when it surfaces.

The literature establishes both that accountability mechanisms exist and that their effectiveness depends on whether their outputs are surfaced and combined. Accountability Routing is a contribution to the surfacing-and-combining layer.

## 2.3 Audit, transparency, and the limits of disclosure

Three threads of work directly inform the v0.5 design.

Performance audit as institutional practice is documented in [Pollitt, 2003] and [Power, 1997]. Performance audits are not adjudication; they document procedural and outcome gaps and recommend administrative response. Treating them as routing-grade signals — rather than as verdicts — matches how the audit institutions themselves understand their work.

Transparency and disclosure have been examined extensively in [Fung et al., 2007], [Heald, 2006], and [Hood, 2010]. The consistent finding is that disclosure alone is insufficient; what matters is whether disclosed information is intelligible, accessible, and actionable to the right audience. Accountability Routing addresses the *intelligible-across-channels* sub-problem.

Risk-based regulatory triage, particularly [Sparrow, 2000], offers the closest methodological precedent for what v0.5 attempts. Sparrow's *problem-oriented* enforcement frames the regulator's task as identifying high-risk patterns from a noisy signal stream, then deploying scarce investigative attention to the patterns that warrant it. The framework in this paper does the same thing for cross-channel accountability data, with the explicit constraint that the *deployment of investigative attention* is the prerogative of constitutional bodies, not of the framework.

## 2.4 Epidemiological analogy

I borrow the *symptom-checker* and *outbreak-detection* metaphors from public-health surveillance. [Kulldorff, 1997] introduced the spatial scan statistic for detecting geographic clusters of disease incidence; it has since become a standard tool in public-health surveillance. [Buckeridge, 2007] reviewed syndromic surveillance as an early-warning mechanism that watches symptoms in pre-clinical traces (over-the-counter purchases, school absences, emergency-room chief complaints) rather than confirmed diagnoses. The architectural shape is identical to what Accountability Routing attempts on Indian government records: many partial observers, each producing trace data that is informative in aggregate.

[Kleinberg et al., 2015] frame this class of problem as *prediction-policy* problems — situations where good predictions of "where to look" enable better deployment of human attention without requiring causal claims about *what* will be found. v0.5 is a prediction-policy artifact in exactly this sense.

The analogy stops where epidemiology requires it to stop. Diseases have biological ground truth; corruption does not. A bacterial infection can be confirmed by culture; an audit irregularity cannot. The metaphor structures the *shape* of the framework — many channels, divergence as signal, routing to specialists — but never imports medical certainty.


# 3. Architecture and Methodology

## 3.1 Five-channel target architecture

Accountability Routing is designed around five distinct reporting channels with structurally different incentives. v0.5 implements two of them.

**Channel 1 — Committee on Government Assurances disposal.** Both houses of Parliament maintain Committees on Government Assurances that track ministerial commitments made on the floor of the house until those commitments are formally fulfilled, dropped, extended, or otherwise disposed. The committee's incentive is procedural closure: an assurance is "disposed" when the ministry has provided a reply that the committee accepts. This produces a *ritual-closure bias* — disposal can occur without independent confirmation that the underlying commitment was substantively fulfilled. v0.5 defers this channel to v1.0 because the relevant sansad.in pages are JavaScript-rendered and require browser-driven extraction not available in my sandbox.

**Channel 2 — PIB releases and ministry annual reports.** The Press Information Bureau and ministry communications offices publish ministry-self-narrated accounts of scheme progress. The incentive is positive framing: PIB releases tend to emphasize launches, milestones, and beneficiary counts rather than implementation gaps. v0.5 defers this channel to v1.0 because pib.gov.in returned HTTP 403 to my development IP range across multiple endpoints.

**Channel 3 — CAG performance audits and PAC reports.** The Comptroller and Auditor General audits scheme implementation under constitutional mandate and tables performance audit reports in Parliament. The incentive is external verification of state action against documented commitments. CAG reports have a known temporal lag of 18 to 36 months between observation and publication. **v0.5 implements this channel.**

**Channel 4 — Follow-up parliamentary questions (Rajya Sabha).** Members of Parliament file written questions ("starred" for oral answer, "unstarred" for written answer only) to ministers, with the answers published in the official record. The Rajya Sabha Secretariat publishes the resulting data tables to data.gov.in as structured catalog entries. The incentive is political salience: MPs file questions where their constituents, parties, or media find them politically attractive. **v0.5 implements this channel via data.gov.in catalog metadata.**

**Channel 5 — Citizen-complaint topology.** Citizens file complaints through CPGRAMS (the central public grievance portal), state-level grievance portals (UP Jansunwai, Madhya Pradesh CM Helpline, and equivalents), scheme-specific helplines, and adversarial archives such as ipaidabribe.com. The incentive is direct experience reporting, with structural under-coverage of populations that lack internet access, literacy, or willingness to navigate a grievance portal. v0.5 defers this channel to v2.0.

The architectural point worth noting is that the five channels have *structurally different* attention incentives. Channel 2 over-claims fulfillment; Channel 3 under-claims with temporal lag; Channel 4 follows political salience; Channel 1 ritually closes; Channel 5 under-reports demographically. The framework treats these biases as features rather than noise: the divergence pattern across channels is precisely what carries the accountability signal.

## 3.2 Backward pre-registration protocol

v0.5's empirical claims rest on what I call *backward pre-registration* — a retrospective rule-freezing protocol for already-resolved public records, not a substitute for formal forward-looking pre-registration. Standard pre-registration is forward-looking: a researcher publicly registers hypotheses, methods, and analysis plans before collecting data, binding the design and preventing post-hoc adjustment.

I cannot do forward-looking pre-registration on v0.5 because the data already exists. CAG has been publishing performance audits since the 1970s; Rajya Sabha has been publishing PQ-answer datasets to data.gov.in since 2017. The relevant historical window — 2009–2026 for CAG, 2017–2025 for Rajya Sabha — is fully resolved.

Backward pre-registration is the next-best epistemic move. I freeze rules before reporting results — documenting the channel set, scheme dictionary, report universe, match rule, divergence formula, and temporal splits up front — so a reviewer can check whether the reported numbers match the locked design. It is reproducible and auditable; it is not a substitute for prospective validation, which v2.0 will provide. The commitments I lock are:

- The channel set is fixed as the five channels above; v0.5 reports only on Channels 3 and 4.
- The scheme tag dictionary is fixed at 12 priority-scheme keywords: PMAY, Awas Yojana, MGNREGA, NREGA, Job Card, NFSA, PDS, Ayushman, PMJAY, PMJDY, Jan Dhan, Ration Card.
- The CAG report universe is the 234 union-government performance audit reports listed at `cag.gov.in/en/audit-report?report_type=54&gt=50` as of the v0.5 freeze date.
- The Rajya Sabha PQ universe is all data.gov.in catalog records whose primary publisher is "Rajya Sabha" and whose title matches at least one of the 12 priority-scheme keywords.
- The match rule is exact scheme-tag intersection between a CAG paragraph and a Rajya Sabha dataset.
- The divergence formula is `log10((cag_share + ε) / (rs_share + ε))` with ε = 10⁻⁶.
- The training/test temporal split, where applicable, is locked to CAG reports tabled by the freeze date.

## 3.3 Data ingestion

CAG ingestion proceeds through three stages. First, a paginated crawl of the report-listing endpoint produces a catalog of all 234 performance audit reports tabled 2009–2026, with report number, title, ministry inference, sector tag, and detail-page URL. Second, the detail-page parser extracts the direct PDF URL and reported file size. Third, the PDF downloader retrieves each report and caches it locally. All requests use a polite delay (1 second per listing page, no rate limit observed on PDF downloads) and a research-identifying User-Agent.

Rajya Sabha ingestion proceeds via the data.gov.in `/lists` API endpoint. For each of the 12 priority-scheme keywords, the catalog client retrieves all matching records using paginated `filters[title]=keyword` queries. For each record, the client extracts: resource UUID, dataset title, description, organization (which identifies the publisher as Rajya Sabha vs. ministry), sector, creation date, and (where parseable from the title) the underlying parliamentary question's date and starred/unstarred type. The catalog API returned all metadata without per-dataset subscription; the deeper resource-fetch endpoint, which returns the actual table contents, requires per-dataset subscription that I did not obtain in time for v0.5.

Both pipelines emit JSON-lines artifacts to `data/raw/` and `data/processed/`, organized by source channel and processing stage.

## 3.4 PDF text extraction and audit-paragraph segmentation

CAG performance audits are paragraph-structured documents. Each performance audit is segmented into chapters; each chapter into sections numbered N.M (e.g., 3.4); each section into sub-paragraphs N.M.P (e.g., 3.4.2). The numbering convention is consistent across reports tabled since approximately 2018.

I extract audit paragraphs using `pdfplumber` for digital-native PDFs, with a regex-based segmenter that respects:

```
^(\d+(\.\d+){1,3})\s+ → start of a numbered paragraph
^(CHAPTER\s+[IVX0-9]+|EXECUTIVE\s+SUMMARY|RECOMMENDATIONS)\s*$ → chapter boundary
```

For each extracted paragraph the pipeline records: source PDF ID, paragraph ID (e.g., "3.4.2"), chapter context, paragraph heading (the title of the section), full body text, page range, and the schemes and ministries mentioned anywhere in the body. Scheme detection uses a hand-curated regex set for the twelve priority-scheme keywords plus their Hindi and acronym variants.

Performance audit reports tabled before approximately 2018 are distributed as scanned-image PDFs and produce zero extractable text. v0.5 documents this as a known limitation. The only CAG performance audit on the Indira Awaas Yojana / Pradhan Mantri Awas Yojana - Gramin scheme in the archive — Report No. 37 of 2014, 197 pages, 84 MB — is one such scanned PDF. The OCR pipeline that would recover it is deferred to v1.0.

## 3.5 Reproducibility boundary

The entire v0.5 pipeline reproduces from a clean checkout in under thirty minutes. The relevant commands are documented in Section 9. The reproducibility boundary is: the CAG archive at `cag.gov.in` and the data.gov.in catalog must remain accessible. Both are official Government of India services that I have no reason to expect will become unavailable, but neither is under my control. The downloaded PDFs and the catalog JSONL artifacts are versioned to Zenodo alongside this paper for the purpose of long-term reproducibility independent of source-portal stability.


# 4. Core Technical Contribution: Cross-Channel Divergence

## 4.1 Unit of observation

The unit of observation in v0.5 is the *(scheme, channel)* pair. For Channel 3 (CAG), each extracted audit paragraph that mentions one or more priority schemes generates one observation per mentioned scheme. For Channel 4 (Rajya Sabha PQ catalog), each catalog dataset whose title contains a priority-scheme keyword generates one observation for that scheme.

Both channels are pre-deduplicated within themselves: a paragraph mentioning DDUGJY and Saubhagya generates two observations (one each), but the same DDUGJY paragraph is not double-counted. A Rajya Sabha dataset matched by both "PMAY" and "Awas Yojana" sweeps appears once in the unique-resource set.

## 4.2 Match rule

A CAG paragraph p matches a Rajya Sabha dataset q if and only if the set of priority-scheme tags assigned to p and q has a non-empty intersection:

```
match(p, q) := |schemes(p) ∩ schemes(q)| ≥ 1
```

The match rule is intentionally permissive. It is meant to surface co-occurrence at the scheme level for triage, not to assert causality or topical alignment. Sharper matching — by sub-scheme component, by district, by financial year — is deferred to v1.0 once entity resolution across heterogeneous bureaucratic prose has been validated.

## 4.3 Divergence score

For each priority scheme s, I define:

```
cag_share(s) := |{p in P_CAG : s in schemes(p)}| / |P_CAG|

rs_share(s)  := |{q in P_RS  : s in schemes(q)}| / |P_RS|

divergence(s) := log10((cag_share(s) + ε) / (rs_share(s) + ε))
```

with ε = 10⁻⁶ for numerical stability when one share is zero. The score is signed:

- divergence > 0 → CAG over-attends scheme s relative to Rajya Sabha
- divergence < 0 → Rajya Sabha over-attends scheme s relative to CAG
- |divergence| ≈ 0 → channels in proportional agreement on scheme priority
- |divergence| very large → one channel attends; the other does not — a candidate symptom

## 4.4 Interpretation

A positive divergence score means the formal audit apparatus has produced proportionally more attention to a scheme than the political-question apparatus has produced. This pattern is consistent with: (a) a scheme that audit has identified as worth examining, (b) a scheme whose political salience is muted relative to its administrative complexity, or (c) a scheme that has had recent audit cycles but pre-election or recess-period political attention.

A negative divergence score means the political-question apparatus has produced proportionally more attention to a scheme than the formal audit apparatus has produced. This pattern is consistent with: (a) a scheme that politicians find newsworthy but audit has not yet examined or has not yet released findings on, (b) a scheme whose audit findings are in the 18-to-36-month lag window, (c) a scheme that primarily affects state-level implementation (which central CAG audits sample less densely), or (d) a scheme that is genuinely under-audited for its policy importance.

The framework does not adjudicate between these interpretations. It surfaces the asymmetry and routes it for specialist review.

## 4.5 Why log-ratio

I chose `log10` of the ratio rather than a difference or a Jaccard-style index for three reasons. First, log-ratio is symmetric around zero and gives equal magnitude to "10× more CAG" and "10× more RS" cases, which matches the routing-symmetry intent. Second, log-ratio scales gracefully when one channel has zero attention on a scheme (which Jaccard handles poorly). Third, log-ratio's interpretation as orders-of-magnitude attention asymmetry is directly intelligible to non-statistical readers, which matters for a paper written for civic-technology and journalism audiences.

The ε regularization (10⁻⁶) is the smallest perturbation that keeps the formula defined when one share is exactly zero. Schemes with extreme negative divergence (e.g., −4.93 for PMAY-U in the v0.5 sample) reflect this regularization: with cag_share exactly zero and rs_share ≈ 0.084, the score is `log10(ε / 0.084) ≈ −4.92`. The interpretation is "CAG attention is at floor; Rajya Sabha attention is substantial." The score's exact value at the floor is less meaningful than its position in the ranking.


# 5. Lifecycle and Process

## 5.1 From raw government traces to symptoms

The v0.5 pipeline is a linear sequence of stages with explicit intermediate artifacts at each boundary.

```
crawl → catalog → download → extract → tag → match → score → route
   |        |          |        |       |       |       |       |
   v        v          v        v       v       v       v       v
listing  metadata    PDFs    paragraphs scheme  pairs  divergence  routing
.jsonl   .jsonl      *.pdf   .jsonl    -tagged  .jsonl  table     recommendation
                                       paras
```

Each stage's output is the canonical input to the next, and each stage is independently re-runnable. The pipeline is idempotent: re-running any stage produces output identical (up to timestamps) to the previous run, given the same source data.

## 5.2 Backward pre-registration lifecycle

The backward pre-registration commitments listed in Section 3.2 are checked at evaluation time, not enforced procedurally. A future contributor who wants to add a thirteenth priority scheme is welcome to do so; the v0.5 results in this paper, however, were computed against the locked twelve-scheme dictionary.

The freeze date for v0.5 is the date of paper upload to Zenodo. CAG reports tabled after the freeze date and Rajya Sabha datasets published after the freeze date are *not* included in the v0.5 results, even if the pipeline re-runs after the freeze. The v1.0 release will refresh both corpora with content added between the v0.5 and v1.0 freeze dates.

## 5.3 Version lifecycle

v0.5 implements Channels 3 and 4 with backward pre-registration on resolved 2009–2026 data. v1.0, planned for Q4 2026, adds Channels 1 and 2 (Committee on Government Assurances; PIB and ministry self-reporting) and improves extraction quality with OCR for scanned CAG reports and entity resolution for cross-channel scheme alignment. v2.0, planned for late 2027 or 2028, adds Channel 5 (citizen-complaint topology) and the prospective T+18 validation: assurances and audit findings frozen at v1.0 freeze date are scored against actual institutional outcomes (additional CAG mentions, PAC recommendations, recurring PQs, court interventions) that materialize in the subsequent eighteen-month window.

Each version is published as a separate Zenodo release with its own DOI under a single parent DOI for the series. Versioning is first-class in Zenodo's metadata schema; the series structure is intentional, not a workaround.

## 5.4 Data quality lifecycle

Three classes of data-quality issue affect v0.5 and are documented in the artifact bundle.

PDF extraction is imperfect. The regex-based paragraph segmenter recovers approximately 60–90 paragraphs per audit report depending on report length and structure. Some paragraphs include trailing table fragments where the segmenter could not cleanly separate prose from tabular content. The body of every extracted paragraph is preserved in raw form, so downstream consumers can re-segment if needed.

Scheme tagging is keyword-based. The framework recognizes "PMAY-G" and "Pradhan Mantri Awaas Yojana Gramin" as the same scheme, but a scheme described entirely through synonymous reference ("the rural-housing program," without a canonical name) will not match. The keyword dictionary is documented in `src/ingest/cag_pdf.py` and `src/ingest/rs_pq_extractor.py`.

Catalog metadata for Rajya Sabha PQs is incomplete. Of 2,443 Rajya Sabha datasets in the v0.5 corpus, 215 have parseable question-date and question-type metadata in their titles; the remaining 2,228 are scheme-tagged but lack temporal metadata. v0.5 uses only the scheme tag for cross-channel matching, so the temporal-metadata gap does not affect the headline match-rate. It does, however, limit the temporal-window analysis described in Section 6.


# 6. Cross-Channel Synchronization and Divergence

## 6.1 Why accountability channels drift

The Comptroller and Auditor General is a constitutional body that operates on a multi-year audit cycle, with reports tabled in Parliament eighteen to thirty-six months after fieldwork begins. Performance audits are selected by CAG's own internal prioritization; not every scheme gets audited every cycle. The publishing convention is the audit-paragraph format: numbered findings, often hundreds per report.

The Rajya Sabha is the upper house of Parliament. Its members file questions to ministers on the day-to-day political agenda. Questions are filtered by ministers' question-day allocation and committee structures, and the resulting answers are published as one-shot data tables on data.gov.in. The publishing cadence is session-driven: heavy publication during budget and winter sessions, light publication during recess.

The two channels therefore drift even on the same scheme. CAG's attention to PMKVY surfaces three years after the audit fieldwork was conducted; Rajya Sabha's attention to PMKVY surfaces in the budget-session days when MPs raise the same question annually. The drift is structural, not pathological. Cross-channel divergence at the *scheme aggregate* level captures the cumulative asymmetry across the entire window.

## 6.2 Aggregate match rate

In the v0.5 seven-report sample, 299 of 566 CAG audit paragraphs (53%) match at least one Rajya Sabha PQ dataset by shared scheme tag. The 53% headline figure is the empirical floor of v0.5's claim: across a heterogeneous seven-report sample spanning a seventeen-year window, more than half of formal-audit findings have at least one matching parliamentary-attention event on the same scheme.

The match rate stratifies. Restricting to the five-report sample of priority-scheme audits — Report No. 17 of 2025 (DDUGJY/Saubhagya), Report No. 11 of 2023 (Ayushman Bharat), Report No. 6 of 2013 (MGNREGA), Report No. 54 of 2015 (NFSA), Report No. 20 of 2025 (PMKVY) — yields 77%. Restricting further to the single DDUGJY-anchored report yields 82%. The signal is robust at every aggregation level: when CAG audits a scheme, parliamentary scrutiny of that scheme is also observable in over half of the audit paragraphs.

The total pair count across the seven-report corpus is 32,722. Adding two further reports (NSAP welfare-pension audit, food-grain storage audit) brings the total to 35,411 with the broader scheme set.

## 6.3 Per-scheme divergence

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
| Atal Pension | 0 | 8 | −3.515 | RS |
| PM-KISAN | 0 | 21 | −3.934 | RS |
| PMJDY | 0 | 39 | −4.203 | RS |
| **PMAY-U** | **0** | **206** | **−4.926** | **RS — standout outlier** |

Two structurally distinct clusters emerge from the v0.5 sample.

A **CAG-leaning cluster** — Saubhagya, DDUGJY, PDS, NFSA, Ayushman, PMKVY — exhibits formal audit attention proportional to or exceeding parliamentary-question volume. The framework reads these as schemes where institutional accountability mechanisms are mutually engaged.

A **Rajya Sabha-leaning cluster** — MGNREGA, PMAY-G, Atal Pension, PM-KISAN, PMJDY, PMAY-U — receives substantial parliamentary attention but markedly less formal CAG audit coverage in the v0.5 sample. The framework treats these as candidate accountability asymmetries warranting targeted review.

## 6.4 The PMAY-U outlier

PMAY-U — Pradhan Mantri Awas Yojana - Urban, the urban housing flagship — is the v0.5 standout outlier. 206 Rajya Sabha PQ datasets mention PMAY-U in their titles. Zero CAG audit paragraphs in the seven-report sample mention PMAY-U.

Three interpretations are consistent with this pattern, and the framework does not adjudicate between them. First, PMAY-U may have audit attention that has not yet been published — performance audits operate on multi-year cycles, and the absence of PMAY-U paragraphs in the v0.5 seven-report sample is not the same as absence from the full 234-report CAG archive. Second, PMAY-U may be primarily implemented through state-level urban-development bodies that fall outside the union-government CAG performance audit scope, with parallel state CAG audits that v0.5 does not ingest. Third, PMAY-U may be a genuinely under-audited program relative to its parliamentary salience.

Whichever interpretation is correct, the framework's correct response is to route this pattern for specialist review. The Comptroller and Auditor General is the natural specialist for the first and third interpretations; the State CAGs are the natural specialist for the second. The framework's output would be: *"PMAY-U exhibits substantial parliamentary-question attention (206 datasets) without corresponding CAG performance-audit paragraphs in the v0.5 sample. This warrants review of audit coverage by CAG and the State Accountants General."*

The framework does not say PMAY-U is corrupt, mismanaged, or inadequate. It says the audit-vs-parliamentary attention is asymmetric, and that asymmetry warrants targeted review.

## 6.5 A concrete walkthrough — DDUGJY/Saubhagya cost concerns

CAG Report No. 17 of 2025 audits the Deen Dayal Upadhyaya Gram Jyoti Yojana (rural electrification, Ministry of Power) jointly with the Pradhan Mantri Sahaj Bijli Har Ghar Yojana (Saubhagya, household electrification). Audit paragraph 5.43 in the Executive Summary records:

> *"… 1.70 per cent, 1.76 per cent and 1.70 per cent respectively of the project cost without [commensurate completion] …"*

In three districts, approximately 1.7% of allocated project cost was incurred without corresponding visible deliverable completion at audit time.

Cross-referencing this paragraph against the v0.5 Rajya Sabha corpus by shared scheme tag returns 56 datasets touching DDUGJY or Saubhagya. Two are temporally proximate to the audit period and directly relevant:

- **Resource `72dd27c2-95ae-4686-b8ba-ec38fea11e5f`**, dated 2022-02-08: *"District-wise Solar Home Light Systems Installed under Saubhagya Yojana (in reply to Unstarred Question)."*
- **Resource `73ef33e6-0cc9-4501-85e2-b944bc41bdbf`**, dated 2023-03-14: *"District-wise Status of Household Electrification under Pradhan Mantri Sahaj Bijli Har Ghar Yojana (in reply to Unstarred Question)."*

The mechanism is concrete. CAG's audit flagged sub-completion at the district level. In the months around the audit cycle, parliamentary questions independently sought district-wise implementation status for the same scheme. The two channels surface the same accountability concern through structurally independent institutional pathways.

Repeat this pattern across 265 cross-referenced CAG paragraphs and seven priority schemes, and v0.5's central claim is empirically grounded: cross-channel scheme overlap between formal audit and parliamentary attention is detectable, substantial, and interpretable.


# 7. Epidemiological Triage and Forward-Looking Routing

## 7.1 Symptom classes

The framework distinguishes four symptom classes from the cross-channel data alone, before any escalation routing is applied.

A *CAG-heavy* symptom is a scheme where audit attention exceeds parliamentary attention by a substantial margin. Saubhagya and DDUGJY in the v0.5 sample fall in this class. Triage reading: the formal audit apparatus has identified concerns that the political-question apparatus has not yet amplified.

A *Rajya Sabha-heavy* symptom is a scheme where parliamentary attention exceeds audit attention by a substantial margin. PMAY-U is the standout in v0.5. Triage reading: the political-question apparatus is engaged but formal audit verification is lagging or absent.

A *both-heavy* symptom is a scheme where both channels are active. Ayushman Bharat and PMKVY in the v0.5 sample exhibit this pattern. Triage reading: the scheme is under joint scrutiny; investigators have access to corroborating signals from independent sources.

A *both-silent* symptom is a scheme where neither channel is active. By construction, v0.5 cannot detect this directly: the corpus only includes schemes for which at least one channel registers attention. Detecting both-silent symptoms is a v1.0 contribution, requiring an exogenous list of priority schemes against which to measure observed silence.

## 7.2 Illustrative escalation matrix

v0.5 includes an illustrative escalation matrix as an appendix-grade artifact. It is *not* validated against expert legal review or historical case outcomes — that validation is deferred to v1.0.

| Detected pattern                                       | Recommended forum (illustrative)                                         |
| ------------------------------------------------------ | ------------------------------------------------------------------------ |
| Single-actor audit concern at ward/GP/FPS scale        | District Magistrate or department vigilance officer                      |
| Block- or district-wide audit concern                  | State Vigilance Commission or State Lokayukta                            |
| State-wide single-ministry pattern                     | Central Vigilance Commission and ministry secretary                      |
| Pattern involving covered senior public servant        | Lokpal of India                                                          |
| Multi-state institutional pattern                      | Parliamentary Standing Committee, with Lok Sabha follow-up questions     |
| Financial irregularity at scale                        | CAG performance-audit referral; Public Accounts Committee                |
| Pattern persistent across electoral cycles             | High Court Article 226 writ petition candidate                           |
| Cognizable criminal offence with consent precondition  | CBI advisory referral (with applicable approvals)                        |

The matrix terminates at the Lokpal of India and Supreme Court PIL under Article 32 for the gravest constitutionally-routable concerns. The President of India is intentionally *not* a routing terminus: while citizens may constitutionally petition the President, the President's Secretariat operationally forwards petitions to the relevant ministry rather than investigating directly.

The matrix outputs use the locked language form *"Pattern P matches institutional signature S at scale L. Routing to forum F is recommended for investigation."* The strings *"is corruption"* and equivalents never appear in framework outputs. Aggregation is locked to (designation × geographic unit × scheme × time window); the framework never aggregates to individual employee identifiers.

## 7.3 Why routing is not accusation

Routing to a forum is a statement about which institutional competence is best suited to inspect a pattern — not a statement about what that inspection will find. This distinction matters in Indian jurisdiction because defamation law is publisher-hostile: naming an individual official as corrupt, even with supporting evidence, exposes the publisher to criminal liability under the Bharatiya Nyaya Sanhita and the older Indian Penal Code. The framework's aggregation-only output and routing-not-diagnosis language are designed to keep its outputs informational rather than accusatory.

## 7.4 Forward-looking T+18 design

The prospective validation track that v2.0 will implement is structured as follows. At v1.0 freeze date, the framework will emit routing recommendations for all currently-anomalous patterns: PMAY-U Rajya Sabha-lean, Atal Pension Rajya Sabha-lean, any new patterns surfaced by v1.0's expanded channel coverage. Each recommendation will name the forum and the pattern.

For the subsequent eighteen months, the v2.0 build will track whether the recommended forum acts on the pattern: new CAG performance audit on PMAY-U, new PAC recommendation, new parliamentary committee inquiry, new CBI registration, new court PIL. Each forum-action that occurs is scored against the v1.0-locked recommendation.

The hypothesis is that v1.0-flagged patterns receive forum action at meaningfully higher rates than control patterns matched on scheme, year, and pre-flag attention volume. The hypothesis is testable on resolved data eighteen months after v1.0 ships, which is the natural calendar gate for v2.0.


# 8. Evaluation

## 8.1 Corpus summary

The v0.5 empirical evaluation operates on the following corpora.

For Channel 3 (CAG performance audits), the universe is 234 union-government performance audit reports tabled 2009–2026, indexed from the public archive at `cag.gov.in`. From this universe, seven reports were sampled for paragraph-level extraction: Report No. 17 of 2025 (DDUGJY/Saubhagya), Report No. 11 of 2023 (Ayushman Bharat / PM-JAY), Report No. 6 of 2013 (MGNREGA), Report No. 54 of 2015 (NFSA), Report No. 20 of 2025 (PMKVY), Report No. 10 of 2023 (National Social Assistance Programme), and the 2023 audit of food-grain storage and movement. An eighth report — Report No. 37 of 2014, the only union-level performance audit on the Indira Awaas Yojana / PMAY-G predecessor — could not be extracted because the PDF is a 197-page scanned-image document with zero text extractable by `pdfplumber`. The seven successfully-extracted reports yielded 566 audit paragraphs.

For Channel 4 (Rajya Sabha PQ catalog), the universe is the full data.gov.in catalog. Filtering on the twelve priority-scheme keywords returned 3,748 unique catalog entries; restricting to records whose primary publisher organization is "Rajya Sabha" yielded 2,443 PQ-answer datasets spanning approximately 2017–2025.

## 8.2 Match rate result

The aggregate cross-channel match result is 299 of 566 CAG audit paragraphs matched at least one Rajya Sabha PQ dataset by shared scheme tag, for a 53% paragraph-level match rate. The total number of CAG↔RS pair records — counting every shared-tag pair, not just paragraphs with at least one match — is 32,722 in the seven-report sample and 35,411 with a broader scheme set.

The match rate stratifies cleanly. The five-report priority-scheme sample (excluding the NSAP and food-grain reports) yields a 77% match rate. The single-report DDUGJY-anchored slice yields an 82% match rate. The pattern is consistent: as the scheme set narrows toward audit-heavy priority schemes, the match rate rises, indicating that v0.5's cross-channel signal is strongest where the scheme is itself well-instrumented in both channels.

## 8.3 Divergence result

The per-scheme divergence table reported in Section 6.3 is the v0.5 quantitative deliverable. Two structurally distinct clusters emerge: a CAG-leaning cluster (Saubhagya, DDUGJY, PDS, NFSA, Ayushman, PMKVY) and a Rajya Sabha-leaning cluster (MGNREGA, PMAY-G, Atal Pension, PM-KISAN, PMJDY, PMAY-U). The PMAY-U outlier at −4.93 is the largest single asymmetry in the v0.5 sample.

## 8.4 What the evaluation proves

The evaluation establishes three claims. First, the framework's ingestion and processing pipeline is reproducible: the entire v0.5 corpus regenerates from the documented source URLs in under thirty minutes of compute. Second, cross-channel scheme overlap between CAG performance audits and Rajya Sabha PQ datasets is substantial and consistently above half on every aggregation level tested. Third, scheme-level divergence is interpretable: the two clusters and the PMAY-U outlier correspond to structurally distinct accountability patterns that domain-knowledgeable readers can immediately reason about.

## 8.5 What the evaluation does not prove

The evaluation does not establish corruption, scheme failure, or institutional neglect of any named entity, nor causal claims about the direction of attention flow between channels. It also does not establish that the v0.5 seven-report sample is representative of the full 234-report archive — that claim requires the v1.0 corpus expansion. The seven-report sample is selection-biased toward schemes I knew CAG had audited.

The evaluation establishes that cross-channel scheme co-occurrence can be measured reproducibly and that the measurement surfaces interpretable structural asymmetries. That is the v0.5 claim. Stronger claims belong to v1.0 and v2.0.


# 9. Implementation

## 9.1 Repository structure

The v0.5 codebase is organized into ingestion modules, analysis modules, and supporting infrastructure.

```
src/
  ingest/
    cag_scraper.py        — CAG performance audit listing + PDF download
    cag_pdf.py            — PDF text extraction + audit-paragraph segmentation
    govin_client.py       — data.gov.in API client with .env-based key handling
    govin_catalog.py      — Catalog sweep across priority-scheme keywords
    rs_pq_extractor.py    — Rajya Sabha PQ metadata extraction from catalog
  analysis/
    cross_ref.py          — Cross-channel pair generation
    divergence.py         — Per-scheme log-ratio divergence computation
data/
  raw/cag/                — 234 CAG report listings + 7 downloaded PDFs
  raw/govin/              — 3,748 priority-scheme catalog records
  processed/cag/          — 7 audit-paragraph JSONL files (566 paras total)
  processed/govin/        — 2,443-record Rajya Sabha PQ corpus
  processed/cross_ref/    — Pair records
  processed/divergence/   — Per-scheme divergence table
papers/assurance-divergence/
  paper.md                — This paper
  pre-registration.md     — Backward-pre-registration commitments
  roadmap.md              — v0.5 → v1.0 → v2.0 release plan
```

Each Python module is invokable via `python -m <module>` with documented sub-commands. The full reproduction sequence is:

```
python -m src.ingest.cag_scraper list                  # ~5 minutes
python -m src.ingest.govin_catalog sweep --markdown    # ~8 minutes
python -m src.ingest.rs_pq_extractor extract           # < 1 minute
# (download CAG PDFs by report_id as needed)
python -m src.ingest.cag_pdf extract-all               # ~3 minutes for the 7-report set
python -m src.analysis.cross_ref summary               # < 1 minute
python -m src.analysis.divergence summary --markdown   # < 1 minute
```

## 9.2 Dependencies

The v0.5 pipeline runs on Python 3.13 with three external dependencies: `requests` for HTTP, `beautifulsoup4` for HTML parsing, and `pdfplumber` for PDF text extraction. There are no machine-learning or scientific-computing libraries beyond Python's standard library — no `numpy`, no `scikit-learn`, no PyTorch. The framework is deliberately a methodology and ingestion-layer artifact rather than an ML system, and the dependency tree reflects that scope.

## 9.3 API key handling

The data.gov.in API key is read from a `.env` file at the project root, which is gitignored to prevent accidental commit. The `govin_client.py` module masks the key in all error messages so that exception traces shared with collaborators or pasted into issue reports do not leak credentials. An `.env.example` template documents the expected variable name (`GOV_IN_API_KEY`) without supplying a key.

The data.gov.in key tier obtained for v0.5 grants catalog-browse access but not per-resource fetch access. The architectural implication is documented: v0.5 derives Channel 4 from catalog metadata alone, not from the data tables in the resources. This is sufficient for cross-channel scheme matching but precludes the deeper scheme-content matching that v1.0 will add once resource access is granted.


# 10. Discussion

## 10.1 What Accountability Routing changes

Most accountability-tech work focuses on building dashboards over a single channel — a CAG dashboard, a parliamentary-question dashboard, a citizen-grievance dashboard. Each is useful in its own right. None forces the comparison across channels that is the core operation here.

Accountability Routing shifts the analytical unit from *the document* to *the cross-channel pattern*. The unit of analysis is no longer "what did CAG say about scheme X" but "where do CAG, Parliament, ministry self-report, and citizen complaints disagree about scheme X." The shift makes a different class of question askable: not "is this scheme failing" but "is the institutional accountability apparatus paying proportional attention."

## 10.2 Applications

A working v0.5 — and especially a v1.0 with four implemented channels — is useful to several distinct audiences.

Civic-society monitoring organizations can use the framework to track scheme-level attention asymmetries and prioritize their own investigation. Journalists can use the cross-channel signal as a starting hypothesis for source-driven reporting. Parliamentary research staff (e.g., PRS Legislative Research) can use the catalog of Rajya Sabha PQ datasets as a structured search index for committee preparation. Audit institutions can use the framework's flagged patterns to inform their own report-prioritization meetings. Legal-aid organizations can use the routing recommendations as starting points for PIL filing.

The framework does not replace any of these workflows. It is a measurement layer that the existing workflows can pull from.

## 10.3 Governance risks

The framework's outputs can be misused. A high-divergence scheme score, taken out of context, could be misread as a finding of corruption. A scheme flagged for CVC review could be misinterpreted as already under CVC investigation. A dashboard built on v0.5 outputs without the symptom-checker framing could produce defamatory headlines.

I address these risks at three levels in the design. First, the output language is locked: every framework output uses the form *"Pattern P warrants investigation by forum F,"* and the prohibited strings (*"is corruption,"* *"is corrupt,"* *"guilty,"* *"convicted"*) never appear. Second, the aggregation rule is locked to (designation × geographic unit × scheme × time window); the framework never aggregates to individual employee identifiers. Third, v1.0 will add a tiered disclosure ladder — internal artifact, expert-review memo, civil-society partner briefing, public aggregate report, suppressed-small-area — with right-of-response protocols for any ministry or department named in a public output.

These safeguards do not eliminate misuse risk. They reduce it to levels comparable with other civic-tech artifacts.

## 10.4 Limitations

This v0.5 paper is intentionally narrow. I report the limitations directly because Accountability Routing is useful only if it does not pretend to be more precise than its source channels allow.

1. **Scanned-PDF constraint.** Many CAG reports remain PDF-first, and reports tabled before approximately 2018 are scanned-image documents with no extractable text. Report No. 37 of 2014, the only CAG performance audit on the Indira Awaas Yojana / PMAY-G predecessor, is one such document — 197 pages, 84 megabytes, zero characters of extractable text via `pdfplumber`. A missing extracted paragraph is therefore not equivalent to a missing audit observation. OCR-based ingestion of scanned reports is deferred to v1.0.

2. **Channel coverage.** v0.5 implements two channels: CAG performance audits and Rajya Sabha parliamentary-question metadata. **Channel 1** (Committee on Government Assurances disposal) is deferred to v1.0; sansad.in's committee-section navigation is JavaScript-rendered and was not traversable from my development environment. **Channel 2** (PIB releases and ministry annual reports) is also deferred to v1.0; pib.gov.in returned HTTP 403 to my development IP range on every endpoint tested. The current paper therefore measures only a partial accountability surface.

3. **Channel 5 deferral.** **Channel 5**, citizen-complaint topology, is deferred to v2.0. This includes CPGRAMS, state grievance portals, scheme helplines, ipaidabribe.com geotagged reports, and other citizen-facing traces. I defer Channel 5 because integrating it requires reporting-propensity adjustment for demographic skew (urban, middle-class, English-fluent bias in digital complaint platforms) and privacy-preserving aggregation policies that v0.5 should not claim to have validated.

4. **Backward pre-registration is not prospective validation.** The empirical core is a backward pre-registration on resolved 2009–2026 CAG data and 2017–2025 Rajya Sabha catalog data. I freeze rules before the final run, but the historical period is already complete. This makes the exercise reproducible and auditable; it does not make it a prospective early-warning test. The prospective T+18 validation is deferred to v2.0.

5. **Escalation matrix validation deferral.** The routing matrix in v0.5 is illustrative. I can say a pattern looks audit-heavy or parliamentary-heavy, but I cannot claim that CAG, CVC, Lokpal, courts, CBI, or parliamentary committees have validated my routing rules against their own working understanding. Formal review of the escalation matrix is deferred to v1.0.

6. **Sample bias.** The seven-report CAG sample is biased toward schemes I knew CAG had audited. With the full 234-report corpus available and OCR-enabled ingestion of pre-2018 scanned reports, several of the negative-divergence outliers in Section 6.3 — especially PMAY-G — would likely shift. The v0.5 divergence table should be read as a methodology demonstration rather than a definitive ranking.

7. **No corruption diagnosis.** A divergence outlier is a symptom, not a verdict. PMAY-U, DDUGJY, Saubhagya, PM-KISAN, PMJDY, or any other scheme may appear asymmetric for administrative, reporting, political, audit-cycle, or data-availability reasons. Only lawful institutions can investigate and adjudicate wrongdoing. The framework's outputs are advisory.

## 10.5 v1.0 and v2.0 roadmap

The deferrals above map directly to the next two versions.

v1.0 implements Channels 1 and 2 by either obtaining browser-driven scraping of sansad.in or working with a partner who has India-side network access. v1.0 adds OCR-based ingestion of scanned CAG reports to recover the Indira Awaas Yojana audit and other pre-2018 documents. v1.0 obtains per-resource subscription on data.gov.in to enable Channel 4's deeper content matching beyond catalog metadata. v1.0 commissions expert legal review of the escalation matrix against thirty to fifty case examples and reports inter-coder agreement.

v2.0 implements Channel 5 with the reporting-propensity adjustment described above. v2.0 runs the prospective T+18 validation: freeze v1.0-recommended patterns, score forum-actions over eighteen months, report whether recommendations precede actions at meaningfully higher rates than control. v2.0 considers parallel submission of selected components to FAccT, AAAI AI-for-Social-Impact, or ACM COMPASS for peer-reviewed publication of the methodological contributions.

The series is open: contributors who add channels, schemes, or evaluation tracks can fork and extend the framework. The CC-BY-SA-4.0 license enables downstream civic-tech reuse without requiring contribution back, but the project welcomes contribution back.


# 11. Conclusion

I have presented Accountability Routing, a public-interest measurement framework that treats Indian public-service-delivery failures as population-scale symptoms rather than legal diagnoses. The framework crawls government accountability channels, measures cross-channel divergence, and routes anomalous patterns toward the constitutional or statutory specialist best positioned to investigate them. It does not declare corruption. It triages.

The contributions of this v0.5 release are:

1. **I contribute a symptom-checker framing for public-service accountability.** I show how audit paragraphs, parliamentary questions, and other institutional traces can be treated as population-scale symptoms that route attention without declaring corruption or guilt. The framework's output language is locked to *"pattern warrants investigation by forum X"* and never asserts wrongdoing.

2. **I contribute a reproducible cross-channel divergence method.** I crawl 234 CAG performance audit reports from 2009–2026, extract 566 audit paragraphs from 7 reports, collect 2,443 Rajya Sabha question datasets across 12 priority-scheme keywords, generate 32,722 cross-channel pair records, and report a 53% CAG↔Rajya Sabha paragraph match rate by shared scheme tag, stratifying to 82% on a single-report DDUGJY-anchored slice.

3. **I contribute a backward pre-registered empirical baseline for future accountability routing.** Using resolved 2009–2026 CAG performance audit data and 2017–2025 Rajya Sabha PQ catalog metadata, I define a v0.5 baseline that v1.0 will extend with Committee on Government Assurances disposal data and PIB / ministry self-reporting, and that v2.0 will extend with Channel 5 citizen-complaint topology and prospective T+18 forum-action evaluation.

Accountability Routing is not a machine for accusing officials. It is a machine for noticing when public records disagree loudly enough that a competent public institution should look.

I report symptoms so that legitimate institutions, not my code, can diagnose them.


## Code and data

Source code is available under CC-BY-SA-4.0. The CAG report PDFs, Rajya Sabha PQ catalog, and derived JSONL artifacts are uploaded to Zenodo with the paper PDF under a versioned parent DOI. This is v0.5 in a planned v0.5 → v1.0 → v2.0 series; v1.0 expands to the four planned government channels with OCR ingestion of scanned CAG reports and expert-reviewed escalation routing; v2.0 adds citizen-complaint topology and prospective T+18 forum-action validation.


## References

[Besley and Burgess, 2002] Besley, T. and Burgess, R. "The Political Economy of Government Responsiveness: Theory and Evidence from India." *Quarterly Journal of Economics*, 117(4):1415–1451.

[Bovens, 2007] Bovens, M. "Analysing and Assessing Accountability: A Conceptual Framework." *European Law Journal*, 13(4):447–468.

[Buckeridge, 2007] Buckeridge, D.L. "Outbreak detection through automated surveillance: A review of the determinants of detection." *Journal of Biomedical Informatics*, 40(4):370–379.

[Comptroller and Auditor General of India, 2009–2026] Comptroller and Auditor General of India. Performance audit report series. cag.gov.in. Reports referenced in the v0.5 corpus: No. 37 of 2014 (IAY/PMAY-G); No. 6 of 2013 (MGNREGA); No. 54 of 2015 (NFSA); No. 11 of 2023 (Ayushman Bharat/PM-JAY); No. 10 of 2023 (NSAP); No. 17 of 2025 (DDUGJY/Saubhagya); No. 20 of 2025 (PMKVY); 2023 audit of food-grain storage and movement.

[Ferraz and Finan, 2008] Ferraz, C. and Finan, F. "Exposing Corrupt Politicians: The Effects of Brazil's Publicly Released Audits on Electoral Outcomes." *Quarterly Journal of Economics*, 123(2):703–745.

[Fung, Graham, and Weil, 2007] Fung, A., Graham, M., and Weil, D. *Full Disclosure: The Perils and Promise of Transparency*. Cambridge University Press.

[Government of India, 2005] Government of India. Right to Information Act, 2005. Gazette of India.

[Government of India, 2013] Government of India. Lokpal and Lokayuktas Act, 2013. Gazette of India.

[Heald, 2006] Heald, D. "Varieties of Transparency." In Hood, C. and Heald, D. (eds.), *Transparency: The Key to Better Governance?*, pp. 25–43. Oxford University Press for the British Academy.

[Hood, 2010] Hood, C. "Accountability and Transparency: Siamese Twins, Matching Parts, Awkward Couple?" *West European Politics*, 33(5):989–1009.

[Jenkins and Goetz, 1999] Jenkins, R. and Goetz, A.M. "Accounts and Accountability: Theoretical Implications of the Right-to-Information Movement in India." *Third World Quarterly*, 20(3):603–622.

[Kleinberg, Ludwig, Mullainathan, and Obermeyer, 2015] Kleinberg, J., Ludwig, J., Mullainathan, S., and Obermeyer, Z. "Prediction Policy Problems." *American Economic Review: Papers and Proceedings*, 105(5):491–495.

[Kulldorff, 1997] Kulldorff, M. "A spatial scan statistic." *Communications in Statistics – Theory and Methods*, 26(6):1481–1496.

[Olken, 2007] Olken, B.A. "Monitoring Corruption: Evidence from a Field Experiment in Indonesia." *Journal of Political Economy*, 115(2):200–249.

[Open Government Data Platform India, 2026] Government of India. data.gov.in catalog and API documentation. Accessed May 2026.

[Pollitt, 2003] Pollitt, C. "Performance Audit in Western Europe: Trends and Choices." *Critical Perspectives on Accounting*, 14(1–2):157–170.

[Power, 1997] Power, M. *The Audit Society: Rituals of Verification*. Oxford University Press.

[Pritchett, 2009] Pritchett, L. "Is India a Flailing State?: Detours on the Four Lane Highway to Modernization." Harvard Kennedy School Faculty Research Working Paper RWP09-013.

[Rajya Sabha Secretariat, 2017–2025] Rajya Sabha Secretariat. Parliamentary-question answer datasets published to data.gov.in.

[Schedler, 1999] Schedler, A. "Conceptualizing Accountability." In Schedler, A., Diamond, L., and Plattner, M.F. (eds.), *The Self-Restraining State: Power and Accountability in New Democracies*, pp. 13–28. Lynne Rienner.

[Sparrow, 2000] Sparrow, M.K. *The Regulatory Craft: Controlling Risks, Solving Problems, and Managing Compliance*. Brookings Institution Press.

[World Bank, 2004] World Bank. *World Development Report 2004: Making Services Work for Poor People*. World Bank and Oxford University Press.
