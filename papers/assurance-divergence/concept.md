# Accountability Routing

**Cross-Channel Divergence, Citizen-Complaint Topology, and Constitutional Escalation for Indian Public Accountability**

> *Concept v0.3 — represents the full ambitious scope across the v0.5 → v1.0 → v2.0 Zenodo series. Locked 2026-05-11.*
>
> **⚠️ For the immediate ship target, read [v0.5-scope.md](./v0.5-scope.md), not this document.** This doc describes the eventual v1.0+ artifact. v0.5 is a focused 4-6 week subset that demonstrates the three core contributions (typology + 4-channel divergence + Signal 2 on MIS deltas) and seeds v1.0 + v2.0.
>
> See [roadmap.md](./roadmap.md) for the version cadence and which contributions land in which version.
>
> *Provenance:* two brainstorms with gpt-5.5 + deepseek-chat (sessions `8eea2eac` and `8d544d39`), three rounds each. Full red-team consolidated; 8 must-fix attacks distributed across v0.5 (3 closed) → v1.0 (5 closed) → v2.0 (all refined). Venue pivot to Zenodo on 2026-05-11 after Pranab confirmed KubeFn-pattern distribution preference.

---

## Working title

*"Accountability Routing: Cross-Channel Divergence Between Government Assurances and Citizen-Complaint Topology in India, with Constitutional-Channel Escalation Recommendations."*

## Framing — the symptom-checker analogy (load-bearing)

The framework is a **population-scale symptom checker for Indian public-service-delivery failures, not a diagnostic tool.** Symptoms = complaint patterns + channel divergence + spatial clusters. Specialists = constitutional bodies (CVC / Lokpal / CAG / SC PIL / High Court writ / CBI / parliamentary standing committee). Triage = the escalation matrix. The framework recommends "see a specialist"; the specialist diagnoses corruption.

This framing is rejected explicitly by reviewers only if it implies guilt. The truth conditions of every framework output are *pattern-warrants-investigation*, never *pattern-results-in-conviction*. Constitutional bodies have their own evidentiary standards and procedures; the framework supplies structured triage evidence for human/legal review, not adjudicatory recommendations.

| Clinical                          | This paper                                                                                  |
| --------------------------------- | ------------------------------------------------------------------------------------------- |
| Symptom                           | Complaint pattern, channel divergence, spatial cluster                                      |
| Symptom checker                   | This framework                                                                              |
| Diagnosis (a finding)             | A finding of corruption — reserved for constitutional bodies, never the framework           |
| Specialist                        | CVC / Lokpal / CAG / High Court / CBI / parliamentary standing committee                    |
| Triage                            | The two-layer escalation matrix (eligibility gates → preference scores)                     |
| Localized infection               | **Signal 1** — local-actor cluster                                                          |
| Systemic disease / outbreak       | **Signal 2** — cross-location institutional pattern (epidemiological outbreak detection)    |
| Acceptable false positives        | Symptom checkers err toward "see a doctor"; routed-but-clean patterns are an accepted cost  |
| Patient confidentiality           | Aggregation to designation × geographic-unit × scheme × time-window; never employee-ID      |
| No DIY treatment                  | The framework does not prescribe action; it routes to the body authorized to act            |
| Severity → urgency of referral    | Severity score → DM vs. CVC vs. Lokpal vs. SC PIL                                           |

## One-paragraph thesis

India's public accountability stack is unusually well-instrumented — Government Assurances tracked by parliamentary committees, ministry self-reports via PIB and annual reports, CAG performance audits, follow-up parliamentary questions, and citizen-side complaint corpora (I Paid a Bribe geotagged bribes, optionally scheme-specific dashboards) — but these channels are read in isolation. The paper builds an incentive-aware temporal evidence graph that links each scheme-anchored Government Assurance to five independent reporting channels, measures divergence patterns as a falsifiable accountability signal under explicit pre-registered models for reporting propensity and scheme-specific exposure, derives two distinct corruption-topology signals from the citizen-complaint channel (local-actor spatial clusters via Getis-Ord G\* and cross-location institutional patterns via Kulldorff space-time scan with shared-parent-ministry constraint), and emits constitutional-channel escalation recommendations using a **two-layer pre-registered matrix** that separates statutory eligibility (forum-by-forum predicates) from substantive preference, returning "legal review required" rather than a recommendation where jurisdiction is ambiguous. The pre-registered claim is that cross-channel divergence at procedural closure plus complaint-topology pattern strength — net of reporting-propensity covariates and exposure-denominator adjustments — jointly predict later independent adverse signals (CAG recurrence, PAC non-compliance, recurring parliamentary questions, ministry extensions) at T+12 to T+24 months better than ministry/topic/year baselines and naïve consensus baselines, with all spatial scans subject to Benjamini-Hochberg FDR control and held-out-period confirmation. The paper is timely because all five channels are now digitized at the requisite scale, semantic-memory infrastructure makes cross-source claim resolution tractable for a solo builder, and Lokpal of India (operational since 2019) finally completes the constitutional escalation chain.

## Five stacked contributions

### 1. Typology of Indian Government Assurances + 8-class semantic ontology

First principled categorization by fulfillment-axis:

| Class                        | Definition                                                     | Has substantive-vs-ritual axis? |
| ---------------------------- | -------------------------------------------------------------- | ------------------------------- |
| **Action-commitment**        | "X scheme will be launched / Y action will be taken in Z months" | Yes                             |
| **Budget-commitment**        | "₹Z crore will be allocated for purpose P"                     | Yes                             |
| **Information-commitment**   | "A report / data / reply will be furnished"                    | No — disposal *is* fulfillment  |
| **Consideration-commitment** | "The matter will be examined / committee will be constituted"  | Weak                            |

Divergence analysis runs only on action and budget classes. The semantic extraction layer pre-registers an **8-class ontology** to prevent collapsing different commitment types into a single noisy variable: budgetary allocation / fund release / physical completion / beneficiary receipt / grievance redressal claim / denial-or-no-problem / future promise / legal obligation. The classifier emits an abstention class when confidence is below threshold; per-class precision/recall is pre-registered and reported.

### 2. Five-channel incentive-asymmetry divergence framework

| #   | Channel                                          | Pre-registered bias direction         | Source                                              |
| --- | ------------------------------------------------ | ------------------------------------- | --------------------------------------------------- |
| 1   | Committee on Government Assurances disposal      | Ritual closure (positive, small)      | sansad.in CGA reports (LS + RS)                     |
| 2   | PIB + ministry annual reports                    | Over-claim (positive, large)          | pib.gov.in + ministry websites                      |
| 3   | CAG performance audits + PAC action-taken reports | Under-claim, lagged 18–36 months     | cag.gov.in + parliamentary committee archives       |
| 4   | Follow-up parliamentary questions                | Neutral / slight negative             | sansad.in questions archive                         |
| 5   | Citizen-complaint topology                       | Under-report, demographically-skewed asymmetric | I Paid a Bribe + scheme dashboards (optional) |

Channel 5 outputs are explicitly named **"reported-complaint anomaly"** (not "complaint intensity" or "corruption topology") — the estimand is reported-complaint incidence under known ascertainment constraints, never corruption prevalence.

**Pre-registered structural commitments:**

- Bias *signs* locked; *magnitudes* learned with held-out-period validation
- Sign contradictions on held-out periods reported as falsification, not overwritten
- Channel-bias coefficients re-estimated on rolling 12-month windows with Bai-Perron structural-break test; drift > pre-registered threshold triggers direction-only routing for that window
- Channel 5 cannot independently trigger high-severity routing — requires corroboration from Channel 1–4 divergence

### 3. Two-signal corruption topology — with reporting-propensity adjustment and exposure offsets

#### Signal 1 — Local-actor cluster (single-actor corruption)

**Detection:** Getis-Ord G\* spatial autocorrelation over scheme-tagged complaint counts at GP/ward/FPS resolution, with negative-binomial likelihood and **scheme-specific exposure offset**:

```
Complaints_{g,s,t} ~ NegBin(μ_{g,s,t})
log(μ_{g,s,t}) = log(Exposure_{g,s,t}) + ReportingPropensity_{g,t}·β + LatentFailure_{g,s,t}
```

Where `Exposure_{g,s,t}` is scheme-specific eligible-beneficiary count per (geo-unit × scheme × time):
- PMAY-G/U: sanctioned houses
- NFSA: ration cards / eligible households
- MGNREGA: active job cards
- Ayushman Bharat: empanelled beneficiaries
- PMJDY: active accounts

And `ReportingPropensity_{g,t}` is a hierarchical Bayesian random effect over: internet penetration, literacy rate, NGO density, media market presence, past-election turnout. Clusters surviving both raw and reporting-propensity-adjusted analysis are flagged "robust"; clusters surviving only raw are flagged "reporting-sensitive" and downgraded.

Threshold: G\* z-score ≥ 2.5, p < 0.01 vs. 1000-permutation null, with Benjamini-Hochberg FDR control across the scheme-quarter family.

#### Signal 2 — Cross-location institutional pattern (epidemiological outbreak)

**Methodology:** Kulldorff-style prospective space-time scan statistic (per round-3 synthesizer recommendation: BYM2 demoted to sensitivity analysis only, to avoid the few-schemes hierarchical-shrinkage attack). The scan identifies windows where a `(geo-unit × parent-ministry/scheme-component)` tuple has elevated complaint rates against the negative-binomial null under scheme-specific exposure offsets.

Pre-registered constraints:
- Minimum cluster size: ≥ 3 geographically-distinct units sharing the same parent organization
- Maximum window: 6 months × 50% of all units
- p < 0.01 under permutation null
- FDR control across scheme-quarter families
- Holdout confirmation: cluster discovered in period t must persist in period t+1

Methodological lineage: Kulldorff (2001) space-time scan; SaTScan implementation; not BYM2 in main analysis. Connects the paper to a 25-year peer-reviewed methodology rather than inventing terminology.

### 4. Two-layer constitutional-channel escalation matrix

**Layer 1 — Eligibility gates (statutory predicates):**

```
For each candidate forum F and pattern P, ELIGIBLE(F, P) = True iff
  (jurisdiction(F) ⊇ actor_class(P))
  ∧ (subject_matter(F) ⊇ pattern_type(P))
  ∧ (territorial_nexus(F) satisfied for P)
  ∧ (statutory_thresholds(F) satisfied for P)
  ∧ (alternative_remedies_exhausted(F) for P, if required)
  ∧ (consent / sanction requirements satisfied for P, if required)
```

Forum-by-forum predicate table:

| Forum                    | Required predicates                                  | Excluded actors                          | Output language                       |
| ------------------------ | ---------------------------------------------------- | ---------------------------------------- | ------------------------------------- |
| CVC                      | central public servant + vigilance angle             | state-only actors                        | "vigilance referral candidate"        |
| Lokpal of India          | covered public functionary (Group A/B/C central) + corruption allegation | excluded categories per Lokpal Act §14 | "Lokpal-eligible pattern"      |
| State Lokayukta          | state public servant within state jurisdiction       | central actors                           | "Lokayukta-eligible pattern"          |
| CAG performance audit    | fiscal / accounting / audit trail                    | purely individual grievance              | "audit-risk pattern"                  |
| PAC action-taken         | CAG-prior + parliamentary mandate                    | non-audit issues                         | "PAC follow-up candidate"             |
| High Court Article 226   | territorial nexus + rights / legal duty              | adequate alternative remedy exists       | "writ-review candidate"               |
| Supreme Court PIL Art. 32 | national/systemic rights issue                      | private grievance                        | "PIL-screening candidate"             |
| CBI                      | cognizable offence + DSPE consent + legal trigger    | no consent or legal trigger              | "CBI-legal-trigger required"          |
| Parliamentary committee  | systemic policy implementation pattern               | individual case                          | "standing-committee referral"         |

**Layer 2 — Preference scoring (only among eligible forums):**

For patterns with multiple eligible forums, severity-weighted preference selects the most-appropriate single forum. Where eligibility is ambiguous from available facts, framework emits **"legal review required"** as a first-class output category — never guesses.

**Severity score (Signal 1 + Signal 2 unified, with adjustments):**

```
severity = log10(adjusted_complaint_rate / per_capita_base_rate)
         × log10(scheme_outlay_in_crore + 1)
         × temporal_persistence_months / 12
         × signal_confidence
         × media_independence_factor  // post-PIB severity downweighting
```

Where `media_independence_factor` is downweighted to ≤ 0.6 for complaint surges within 14 days of a major PIB release on the same scheme — addressing Channel-4 ↔ Channel-5 circular causality without excluding observations from cluster detection.

**Rare-route advisory rule:** CBI and SC PIL recommendations are never independently emitted — they require explicit legal-review escalation. Collapses validation to 5 routable destinations (DM/Vigilance, State Lokayukta, CVC, Lokpal, CAG/PAC) where stratified validation is statistically tractable.

**Validation:** 250 expert-coded cases stratified by signal × scale × severity. Single legal expert (≥ 5 years constitutional / administrative law). Agreement target measured by **Cohen's κ ≥ 0.6** (not 70% raw agreement — pre-registered, replaces v0.2.1). Per-forum κ reported separately. Adjacent-forum matches count half.

### 5. Deployable protocol

A quarterly-runnable civic-tech instrument with the same output framing across all channels:

> *"Pattern P matches institutional signature S at scale L. Severity s. Forum F is recommended for investigation (eligibility predicates satisfied). Confidence c. Routing class: routed / candidates-only / legal-review-required."*

Never *"is corruption."* Aggregation locked to designation × geographic-unit × scheme × time-window.

**Disclosure ladder** (responding to GPT-A5 attack on retaliation/governance risk):

1. Internal research artifact (during build)
2. Expert-review-only routing memo (Months 5–6)
3. Civil-society / legal-aid partner briefing (post-paper)
4. Public aggregate report only after harm review (post-paper)
5. No publication for small-area clusters below k-anonymity threshold

## Adverse-signal composite (T+18 months, pre-registered)

For procedurally-closed action and budget assurances, *"later adverse signal"* = any of:

1. CAG performance audit observation on the same scheme + ministry pair
2. PAC raising the same / structurally similar issue in an action-taken report
3. Same-content parliamentary question (semantic sim ≥ 0.85) recurring in a later session
4. Ministry extension request to CGA on a structurally-similar later assurance
5. Signal-1 or Signal-2 cluster active on the named scheme at T+18mo in the citizen-complaint channel (must pass reporting-propensity-adjusted analysis)
6. Material press / civil-society reportage of non-implementation (soft signal, separately tabulated)

The primary composite uses signals 1–5. Signal 6 is reported separately.

## Defensive design — the 8 must-fix attacks and how v0.3 closes them

| #   | Attack                                              | Pre-emption in v0.3                                                                                  |
| --- | --------------------------------------------------- | ---------------------------------------------------------------------------------------------------- |
| 1   | Channel-5 reporting propensity / demographic skew   | Hierarchical Bayesian reporting-propensity model with 5 covariates; raw + adjusted maps reported; raw-only clusters downgraded |
| 2   | Cross-channel entity resolution                     | Confidence-weighted linkage with 5-level taxonomy; gold-standard 300-500 manually-linked records; min Level 3 for divergence claims |
| 3   | Spatial-scan multiple testing / MAUP                | BH-FDR within scheme-quarter family; 1000-permutation null; pre-registered cluster-size/window constraints; holdout-period confirmation |
| 4   | Escalation matrix eligibility vs preference         | Two-layer matrix; forum-by-forum predicate table; "legal review required" as first-class output     |
| 5   | Legal-expert validation reliability                 | Cohen's κ ≥ 0.6 replaces 70% raw agreement; per-forum κ; adjacent-forum half-credit; rare routes advisory-only |
| 6   | Temporal stability of learned bias coefficients     | Rolling 12-month bias re-estimation; Bai-Perron structural-break test; direction-only fallback on drift |
| 7   | Exposure denominators                               | Scheme-specific denominator hierarchy (sanctioned houses / ration cards / job cards / etc.) as offsets in NegBin likelihood; tier-A/B/C quality flags |
| 8   | Channel-4 ↔ Channel-5 circular causality            | DAG pre-registered; 14-day post-PIB severity downweighting (not cluster exclusion); Granger sensitivity test |

## Scope commitments

- **Time:** Lok Sabha 17 + LS 18 to T_freeze
- **Houses:** Lok Sabha primary, Rajya Sabha secondary
- **Schemes:** stratified deep-dive on 6 — PMAY-G, PMAY-U, NFSA/PDS, MGNREGA, Ayushman Bharat, PMJDY
- **Channels:** all 5 load-bearing; Channel 5 scheme-anchored coverage estimated 30–40%
- **Manual audit:** 300 assurances (typology + divergence) + 250 escalation cases (Cohen's κ) + 300-500 ER gold standard

## Effort plan: 28 weeks (phased internally)

Phase-gated to allow internal validation at each milestone — kill-gate at Week 2, defensive checks at Weeks 8 and 16.

| Phase | Weeks | Work                                                                                                |
| ----- | ----- | --------------------------------------------------------------------------------------------------- |
| 0     | 1     | Data accessibility audit across all 5 channels + 6 scheme dashboards + 5 reporting-propensity covariates |
| 0     | 2     | **Kill-gate** — 100 manually-traced scheme-anchored assurances across 5 channels                    |
| 1     | 3–5   | Scraper + canonicalization (4 government channels)                                                  |
| 1     | 6–7   | Channel 5 acquisition (ipaidabribe.com + ministry-handle X scrape + scheme-dashboard deltas)        |
| 2     | 8     | **Mid-check 1** — preliminary divergence visible on 10-assurance pilot                              |
| 2     | 8–11  | Assurance extraction + 8-class ontology classifier + entity resolution with 5-level confidence taxonomy |
| 2     | 12–13 | ER gold standard (300–500 manually-linked records, two coders)                                      |
| 3     | 14–15 | Signal 1 + Signal 2 detectors with NegBin likelihood + scheme-specific exposure offsets             |
| 3     | 16    | Reporting-propensity hierarchical Bayes model + negative-control schemes                            |
| 3     | 17    | **Mid-check 2** — clusters visible on adjusted maps                                                 |
| 4     | 18–19 | Divergence resolver + 7-axis state model + temporal stability test (rolling windows + Bai-Perron)   |
| 4     | 20    | Channel-4 ↔ Channel-5 DAG + Granger sensitivity + post-PIB severity downweighting                   |
| 5     | 21    | Escalation matrix two-layer refactor + forum predicate table + "legal review required" output      |
| 5     | 22    | Pre-registration filed publicly (locked at this point — modifications reported as exploratory)      |
| 6     | 23    | Human-coded validation set (300 assurances, two coders, κ ≥ 0.65)                                   |
| 6     | 24    | Legal-expert review of 250 escalation cases (Cohen's κ ≥ 0.6 target, per-forum)                     |
| 7     | 25–26 | Modeling + ablations vs. all baselines (single-channel, majority vote, truth-discovery, typology-blind, fixed-effects, BYM2-sensitivity) |
| 8     | 27    | Paper draft + civic-tech dashboard prototype                                                         |
| 8     | 28    | Slack (rebuttal prep, revisions, dashboard polish, disclosure-ladder review)                         |

## Kill-gate at Week 2

End-to-end manual trace of 100 sampled scheme-anchored action/budget assurances. Decision tree:

| Result                                                                | Decision                                                       |
| --------------------------------------------------------------------- | -------------------------------------------------------------- |
| ≥ 60 trace cleanly across 4 govt channels AND ≥ 30 have ipaidabribe.com cluster signal | **Proceed** with full v0.3                              |
| ≥ 60 across govt channels, no ipaidabribe.com cluster signal           | **Descope** to v0.1 Assurances-only (drop Channel 5, Signal 1) |
| 30–60 across govt channels                                            | **Pivot** to CAG-recurrence-only sub-paper                     |
| < 30 across govt channels                                             | **Hard pivot** to ipaidabribe-only or RTI precedent paper      |
| Exposure denominators not accessible for ≥ 3 of 6 schemes             | **Drop** affected schemes; re-stratify to 3-4 schemes          |

## Strongest remaining red-team

After 8 must-fix attacks closed, the residual reviewer attacks the paper must absorb in Limitations:

1. **Survivor bias in Assurances corpus** — most corrupt schemes never become formal assurances (policy-level capture leaves no assurance trail). Defense: scope to "implementation corruption in scheme-anchored public services"; quantify estimated coverage (~30% per Sukhtankar & Vaishnav 2025).
2. **Auditor persistence in CAG recurrence** — same auditor flags same issue may reflect persistence not inaction. Defense: control for auditor rotation where data permits; report sensitivity.
3. **Disclosure / governance harms** — public dashboard ranks ministries; lowest-divergence may be most opaque. Defense: disclosure ladder + k-anonymity thresholds + right-of-response protocol + harm review pre-publication.

## Venue cascade

1. **FAccT 2027** — primary; best fit for accountability + measurement + mechanism design
2. **AAAI 2027 AI for Social Impact** — protocol/system framing
3. **ACM COMPASS** — civic-tech-first slice
4. **EMNLP 2026/27 industry/policy track** — typology + 8-class ontology slice
5. **Data & Policy** — natural fallback

## What the paper is NOT

- Not a corruption-detector that names corrupt officers
- Not a replacement for constitutional bodies; a routing layer that calls them
- Not a fact-checking pipeline; channels are strategic agents with structurally-biased reporting
- Not multi-character simulation
- Not a national dashboard for journalists; civic-tech is the third contribution under tiered disclosure

## Future-work paper series

- **Adjournment Is Not Delay** — eCourts hearing-event coordination atlas
- **CIC Precedent Non-Adoption** — institutional non-learning via repeated denials after CIC reversal
- **Booth-Reorganization Access Shocks** — ECI Form-20 + polling-station alignment

## Provenance

- Brainstorm 1 (session `8eea2eac`): scope convergence on Government Assurances cross-channel divergence
- User sharpening 1: folded in citizen-complaint topology + 2-signal corruption detection + constitutional escalation matrix
- User sharpening 2: symptom-checker framing as load-bearing narrative metaphor; Signal 2 reframed as epidemiological outbreak detection
- Brainstorm 2 (session `8d544d39`): red-team identified 10 attacks; 8 deemed must-fix; synthesizer recommended dropping BYM2 in favor of Kulldorff scan; v0.3 locks all 8 fixes

## Action items (Week 1)

See `week-1-checklist.md`.

## Pre-registration

See `pre-registration.md` (v0.3 with all 8 must-fix sections).

## Escalation matrix detail

See `escalation-matrix.md` (v0.3 with two-layer eligibility → preference refactor).
