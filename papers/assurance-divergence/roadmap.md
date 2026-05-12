# Accountability Routing — Version Roadmap

> v0.5 ships in 4-6 weeks (Zenodo). v1.0 + v2.0 inherit the v0.3 ambitious-scope work. None of the red-team design is thrown away — it's deferred to the right version.

**Locked:** 2026-05-11 after venue pivot to Zenodo.

---

## Versioning model

Zenodo treats each version as a linked release with its own DOI under a parent DOI. Standard pattern for evolving research artifacts. The series:

| Version | Target ship date | Scope                                          | Audience expansion              |
| ------- | ---------------- | ---------------------------------------------- | ------------------------------- |
| v0.5    | Late June 2026   | State-side, 4 channels, Signal 2 on MIS deltas | Civic-tech, journalists, policy researchers |
| v1.0    | Q4 2026          | + Citizen complaints (Channel 5), Signal 1, validated escalation matrix | + Civil-society partners |
| v2.0    | Q4 2027 / 2028   | + Prospective T+18 track, full ER gold standard | + Academic credibility track  |

Each version published independently on Zenodo. Optionally a FAccT/AAAI/COMPASS parallel submission can spin out of v1.0 or v2.0 if the work warrants it.

---

## Zenodo v0.5 — "Accountability Routing: Foundations" (4-6 weeks)

**Full scope in:** [v0.5-scope.md](./v0.5-scope.md)

Three contributions:
1. Typology of Indian Government Assurances + 8-class semantic ontology
2. Four-channel incentive-asymmetry divergence framework
3. Signal 2 — Kulldorff outbreak detection on scheme MIS deltas with exposure offsets

Plus:
- Symptom-checker framing (load-bearing narrative)
- Backward pre-registration on 2019-2022 resolved assurances
- Escalation matrix as illustrative appendix (no validation)
- Open-source code + minimal Streamlit/FastAPI dashboard
- CC-BY-SA license

**What's deferred from v0.5:** see § "v1.0 inheritance" below.

---

## Zenodo v1.0 — "Accountability Routing: Citizen-Side" (3-6 months after v0.5)

**Goal:** add the citizen-side half of the framework + validate the escalation matrix + close the v0.5 limitations honestly.

### Additions in v1.0

#### Channel 5 — citizen-complaint topology

- I Paid a Bribe geotagged bribe corpus (~170k reports)
- Optionally state CM helpline aggregates (UP Jansunwai, MP CM Helpline, etc.) where bulk data is accessible
- Reporting-propensity hierarchical Bayesian first stage with 5 covariates (internet penetration, literacy, NGO density, media market presence, past-election turnout)
- Pre-registered sensitivity threshold: if covariates explain > 50% of spatial variance, Channel 5 is treated as a reporting-propensity signal not a corruption proxy

#### Signal 1 — local-actor spatial cluster

- Getis-Ord G\* with negative-binomial likelihood
- Scheme-specific exposure offsets (sanctioned houses, ration cards, job cards, etc.)
- Reporting-propensity-adjusted residuals
- Threshold: z ≥ 2.5, p < 0.01 with BH-FDR control
- Robust vs reporting-sensitive cluster classification

#### Validated escalation matrix

- Two-layer architecture (eligibility gates → preference scoring) — locked in v0.5 appendix
- 30-50 author-curated illustrative cases in v1.0 (vs. 250 in v0.3 ambitious — partner-permitting expansion to 250 in v2.0)
- Cohen's κ measurement on author-curated set
- Per-forum κ reported
- Disclosure ladder + right-of-response protocol operational

#### Channel-4 ↔ Channel-5 circularity adjustment

- DAG pre-registered
- 14-day post-PIB severity downweighting (factor 0.4 within 7d, 0.6 within 14d)
- Granger sensitivity test reported

#### Temporal stability test

- Rolling 12-month bias re-estimation
- Bai-Perron structural-break detection
- Direction-only routing fallback on drift

### Effort estimate: ~12-16 weeks

Compressed to ~4-6 weeks with Claude collaboration. Calendar floor set by 50-100 case civil-society partner annotation work (which can run in parallel).

---

## Zenodo v2.0 — "Accountability Routing: Prospective Validation" (12-18 months after v1.0)

**Goal:** the rigorous-track artifact that earns FAccT/AAAI parallel submission credibility.

### Additions in v2.0

#### Prospective T+18 track

- Predictions filed at v0.5 / v1.0 freeze date materialize by v2.0
- Score the prospective track honestly
- Report both backward and prospective performance

#### Full ER gold standard

- 300-500 double-coded ER pairs
- Two annotators, κ ≥ 0.65 target
- Annotator disagreement adjudication

#### 250-case legal-expert validation

- Single legal expert (≥ 5 years constitutional/administrative law)
- Cohen's κ ≥ 0.6 target on preferred-forum match
- Per-forum κ
- Disagreement taxonomy

#### BYM2 sensitivity analysis

- Hierarchical Bayesian disease-mapping comparison vs. Kulldorff
- Posterior exceedance probability framework

#### Full 6-baseline ablation suite

- Single-channel oracle
- Naïve majority vote
- Yin-class truth discovery
- Typology-blind variant
- Ministry × year × topic fixed-effects
- BYM2 sensitivity variant

#### Civil-society partner validation

- Real-world deployment with LibTech / Satark Nagrik / PRS Legislative Research
- Quarterly dashboard runs
- Right-of-response protocol exercised

### Parallel academic publication

If v2.0 warrants it, spin out a parallel FAccT 2028 or AAAI 2028 submission from the methodological contributions. The Zenodo artifact is the deployable / civic-tech version; the conference paper is the methodological/measurement version. Same substrate, different framings for different audiences.

### Effort estimate: ~16-20 weeks

Hard calendar bottleneck on the prospective T+18 window — that's the entire point of v2.0. Can only ship when the future has materialized.

---

## v1.0 inheritance from v0.3 ambitious work

The v0.3 design documents (concept.md, pre-registration.md, escalation-matrix.md) describe the full v1.0+ scope. Use them as the v1.0 design spec, not the v0.5 design spec.

The 8 must-fix attacks from brainstorm session `8d544d39` are all addressed in v0.3 → v1.0+:

| Must-fix attack                              | v0.5         | v1.0         | v2.0          |
| -------------------------------------------- | ------------ | ------------ | ------------- |
| #1 Reporting propensity                      | N/A (no Ch5) | **Addressed** | Refined       |
| #2 Cross-channel ER                          | 50-case self | 100-case + confidence | 300-500 double-coded |
| #3 Spatial scan multiple testing             | **Addressed** | Addressed   | + BYM2 sensitivity |
| #4 Escalation matrix eligibility refactor    | Table only   | **Addressed** | + 250 expert val |
| #5 Cohen's κ legal validation                | N/A          | 30-50 cases  | 250 cases     |
| #6 Temporal stability                        | Not in scope | **Addressed** | Refined       |
| #7 Exposure denominators                     | **Addressed** | Refined     | Refined       |
| #8 Channel-4 ↔ Channel-5 circularity         | N/A          | **Addressed** | Refined       |

v0.5 closes 3 of 8 must-fixes; v1.0 closes the remaining 5. v2.0 hardens everything.

---

## Why this cadence is the right shape

1. **Speed-to-publication on v0.5.** The brand is established with a DOI in ~6 weeks. Civic-society readers find it. Distribution channel proven via KubeFn precedent.

2. **Real-world feedback shapes v1.0.** v0.5 readers (NGOs, journalists, civic-tech builders) will surface issues that no brainstorm cluster could simulate. v1.0 design benefits from their input.

3. **v2.0 earns academic credibility honestly.** By v2.0, the prospective track has actually materialized — the strongest claim a pre-registered paper can make. Parallel FAccT/AAAI submission is then a natural extension, not a stretch.

4. **No work thrown away.** Every red-team must-fix from session `8d544d39` is addressed by v2.0; they're sequenced across versions instead of bundled.

5. **Pre-registration discipline preserved at every version.** v0.5 backward pre-reg on resolved data; v1.0 prospective pre-reg on then-unresolved data; v2.0 scores the v1.0 prospective track honestly.

---

## What stays canonical across all versions

These never change between v0.5 / v1.0 / v2.0:

- Symptom-checker framing
- Output language: *"pattern warrants investigation by channel X"*
- Aggregation rule: designation × geographic-unit × scheme × time-window; never employee-ID
- Typology of Government Assurances (4 classes)
- 8-class semantic ontology
- Channel bias direction priors
- President of India not in escalation matrix (terminus at Lokpal / SC PIL / CAG)
- CC-BY-SA license

These are the brand. The rest evolves.
