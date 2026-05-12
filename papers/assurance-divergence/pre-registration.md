# Pre-Registration: Accountability Routing v0.3

> *To be filed publicly (OSF or equivalent) before any model training. Anchor commitments. The point is to make falsification possible.*

**Status:** DRAFT v0.3 — to be locked at end of Week 22, before modeling begins in Week 23. v0.3 incorporates the 8 must-fix attacks from red-team brainstorm session `8d544d39`.

---

## 1. Research question

Does cross-channel divergence among India's five institutional reporting channels (Committee on Government Assurances disposal, PIB + ministry self-report, CAG/PAC external audit, follow-up parliamentary questions, citizen-complaint topology) at the time of procedural closure — net of reporting-propensity adjustment and scheme-specific exposure denominators — predict later independent adverse accountability signals at T+12 to T+24 months, better than baselines that ignore channel-incentive asymmetry?

Does the two-layer escalation matrix (statutory eligibility gates → preference scoring) produce routing recommendations that match independent legal-expert judgment at Cohen's κ ≥ 0.6?

## 2. Hypotheses

- **H1 (primary):** A 5-channel divergence score at procedural closure, conditioned on reporting-propensity adjustment and scheme-exposure offsets, predicts the pre-registered T+18-month adverse-signal composite with AUC ≥ 0.05 above the best single-channel baseline.
- **H2:** Divergence prediction lift survives ablation against (a) majority voting, (b) Yin-class truth-discovery, (c) typology-blind variant, (d) ministry × year × topic fixed-effects regression, (e) BYM2-smoothed variant of Signal 2 (sensitivity).
- **H3 (mechanism):** The *direction* of each channel's bias matches the pre-registered direction in §4 below, with at least 4 of 5 channels showing the predicted sign on the held-out test split.
- **H4 (legal-routing validity):** The two-layer escalation matrix produces forum recommendations matching independent legal-expert judgment at Cohen's κ ≥ 0.6 on the preferred forum.
- **H5 (temporal stability):** Channel-bias coefficients estimated on rolling 12-month windows do not exhibit Bai-Perron structural breaks beyond the pre-registered drift threshold; if they do, direction-only routing fallback is reported.

## 3. Typology + 8-class semantic ontology

### Typology of Government Assurances

Pre-registered four-class typology:

1. **Action-commitment** — concrete real-world action with measurable referent
2. **Budget-commitment** — financial allocation with measurable referent
3. **Information-commitment** — promise to furnish report / data / reply
4. **Consideration-commitment** — promise to examine / constitute committee

Divergence analysis runs only on classes 1 and 2. Classes 3 and 4 are tabulated as control.

### 8-class semantic ontology (must-fix #10)

Pre-registered semantic ontology for assurance-content classification — prevents collapsing different commitment types into a single noisy variable:

1. Budgetary allocation
2. Fund release
3. Physical completion
4. Beneficiary receipt
5. Grievance redressal claim
6. Denial / no-problem claim
7. Future promise
8. Legal obligation

Plus an **abstention class** for low-confidence cases. Pre-registered minimum per-class precision/recall thresholds (target ≥ 0.75 for each substantive class; abstention rate < 20% on the validation set). Inter-coder agreement on ontology class targeted at Cohen's κ ≥ 0.70 on a 200-sample calibration set.

## 4. Pre-registered channel bias directions

| Channel                                       | Expected direction                    | Magnitude estimation             |
| --------------------------------------------- | ------------------------------------- | -------------------------------- |
| PIB + ministry annual reports                 | over-claim (positive)                 | learned from training split      |
| Committee on Government Assurances disposal   | ritual closure (positive, smaller)    | learned                          |
| Follow-up parliamentary questions             | neutral / slight negative             | learned                          |
| CAG performance audits + PAC reports          | under-claim, lagged 18–36 months      | learned                          |
| Citizen-complaint topology                    | under-report, demographically-skewed asymmetric | learned              |

**Falsification commitment:** if the learned magnitudes on the held-out test split contradict the pre-registered direction for any channel, this is reported as a falsification result. The paper does not overwrite the prior with the data.

## 4a. Pre-registered corruption-topology signals

**Signal 1 — Local-actor cluster.** Detected via Getis-Ord G\* spatial autocorrelation over scheme-tagged complaint counts at GP/ward/FPS resolution, with negative-binomial likelihood and scheme-specific exposure offset (see §4c). Threshold: z-score ≥ 2.5, p < 0.01 against 1000-permutation null. Subject to BH-FDR control across scheme-quarter family (see §4e).

**Signal 2 — Cross-location institutional pattern (epidemiological outbreak detection).** Detected via Kulldorff prospective space-time scan statistic on negative-binomial likelihood with scheme-specific exposure offset. Constrained to clusters of ≥ 3 geographically-distinct units sharing the same parent ministry/scheme-component as the "vector." Maximum window 6 months × 50% of all units. Threshold p < 0.01 under permutation null. BYM2 hierarchical Bayesian smoothing reported only as sensitivity analysis (per Round-3 synthesizer recommendation; avoids few-schemes overfit attack).

## 4b. Reporting-propensity adjustment (must-fix #1)

**Hierarchical Bayesian first-stage model:**

```
Complaints_{g,s,t} ~ NegBin(μ_{g,s,t}, φ)
log(μ_{g,s,t}) = log(Exposure_{g,s,t}) 
              + α_{g,t} + β·X_{g,t} + γ_s + LatentFailure_{g,s,t}
α_{g,t} ~ N(0, σ²_α)  // district-level random effect
```

Where `X_{g,t}` is the reporting-propensity covariate vector:

1. **Internet penetration** — district-level mobile-broadband subscribers per 100, latest TRAI quarterly report
2. **Literacy rate** — district-level adult literacy, Census 2011 + NFHS-5 update
3. **NGO density** — registered Indian-Trust + Section-8-company count per 100k pop, NGO Darpan + MoF data
4. **Media market presence** — circulation of top-3 vernacular newspapers per 100k pop
5. **Past-election turnout** — Lok Sabha turnout %, latest election

**Pre-registered sensitivity threshold:** if these covariates collectively explain > 50% of spatial variance in Channel-5 complaint rates, Channel-5 is treated as a reporting-propensity signal rather than a corruption-proxy signal in the primary analysis.

**Pre-registered constraint:** unadjusted Channel-5 clusters cannot independently trigger high-severity (τ ≥ 5.5) routing recommendations. Reporting-adjusted clusters can.

**Negative-control schemes:** at least 2 high-media-attention schemes that have no corresponding CAG/PAC adverse signal are pre-registered as negative controls. Clusters appearing only on these schemes are downgraded to "reporting-sensitive" and reported separately.

## 4c. Exposure denominator hierarchy (must-fix #7)

**Pre-registered scheme-specific denominators** used as offsets in the NegBin likelihood:

| Scheme        | Preferred denominator (Tier A)  | Backup denominator (Tier B)        | Source                          |
| ------------- | ------------------------------- | ---------------------------------- | ------------------------------- |
| PMAY-G        | Sanctioned houses per GP        | Active beneficiary households      | PMAY-G dashboard                |
| PMAY-U        | Sanctioned houses per ULB       | Active beneficiary households      | PMAY-U dashboard                |
| NFSA / PDS    | Ration cards per FPS            | Eligible households (NFSA-eligible) | State Food & Civil Supplies     |
| MGNREGA       | Active job cards per GP         | Person-days demanded               | nrega.nic.in MIS                |
| Ayushman Bharat | Empanelled beneficiaries per district | PMJAY card holders         | abdm.gov.in dashboard           |
| PMJDY         | Active accounts per district    | Total accounts opened              | PMJDY dashboard                 |

**Denominator quality tiers:**

- **Tier A** — official scheme-district-month denominator available, used in primary analysis
- **Tier B** — annual district denominator interpolated monthly, used with confidence flag
- **Tier C** — proxy denominator only (e.g., district population), used as last resort; clusters from Tier-C-only schemes are reported separately and excluded from primary results

**Pre-registered fallback:** if Tier A or B denominators are unavailable for any scheme, that scheme is dropped from primary analysis. Clusters from primary-eligible schemes are reported as the main results.

## 4d. Temporal stability test (must-fix #6)

**Rolling-window bias re-estimation:**

- Re-estimate channel-bias coefficients on rolling 12-month windows
- Bai-Perron structural-break test for each channel × window
- Pre-registered drift threshold: standardized magnitude shift ≥ 1.5σ between adjacent windows

**Fallback rule:** when drift exceeds threshold for any channel, the framework falls back to **direction-only routing** for that window — divergence score is signed (sign of expected bias) only, not magnitude-weighted. Reported as a separate result.

**Regime-change covariates:** post-election quarters, post-CAG-personnel-transition periods, post-pandemic indicator, post-ministry-reorganization indicator are pre-registered as regime-change indicators. Tested for systematic association with drift events.

**Temporal validation split:** blocked rather than random:
- Train: Lok Sabha 17 sessions 1–8 (~2019-2022)
- Validate: Lok Sabha 17 sessions 9–17 (~2022-2024)
- Test: Lok Sabha 18 sessions 1–N (~2024-onwards)

## 4e. Multiple-testing control (must-fix #3)

**Benjamini-Hochberg FDR control** within scheme-quarter family for both Signal 1 and Signal 2 scans. Target family-wise FDR ≤ 0.05.

**Permutation null:** 1000 permutations of complaint counts within each scheme-state pair, used to estimate the empirical p-value distribution against which the test statistic is compared.

**Pre-registered cluster constraints (locked before data observation):**

- Spatial unit: GP / ward / FPS (the smallest administrative unit with reliable boundaries)
- Time window sizes: 1 / 3 / 6 / 12 months
- Minimum cluster size: 3 geo-units
- Maximum cluster size: 50% of all units in the scheme
- Minimum severity: τ₁ = 2.5

**Exploratory vs. confirmatory analyses pre-distinguished:**

- Primary scans use the pre-registered constraints and FDR control
- Exploratory scans (different scales, alternative denominators, BYM2 sensitivity) may generate hypotheses only — no escalation recommendation from exploratory clusters

**Holdout-period confirmation:** a cluster discovered in period t must persist or recur in period t+1 to be classified as a "confirmed" cluster for escalation purposes.

**Negative-control battery:** pre-registered placebo tests:
- Fake scheme labels (shuffled across districts)
- Shuffled ministry assignments
- Pre-treatment quarters
- Randomly permuted district labels

A cluster method that flags > 5% of placebo configurations is downgraded.

## 4f. Entity-resolution confidence taxonomy (must-fix #2)

**5-level linkage confidence taxonomy:**

| Level | Description                                                           |
| ----- | --------------------------------------------------------------------- |
| 0     | No match                                                              |
| 1     | Lexical / acronym match only                                          |
| 2     | Scheme-level match (e.g., both reference PMAY-G)                      |
| 3     | Scheme + component match (e.g., both reference PMAY-G installment 3)  |
| 4     | Scheme + component + geography/time-window match                      |
| 5     | Independently human-verified match (gold standard)                    |
|

**Gold standard:** 300–500 manually linked cross-channel records, stratified by scheme × ministry × channel-pair × language. Double-coded by two annotators. Precision/recall reported separately for each channel pair.

**Pre-registered constraint:** Adverse-signal composite participation requires minimum Level 3 match. Escalation recommendations require minimum Level 4 match. Level 1–2 matches alone cannot generate escalation.

**Confidence-weighted divergence:** divergence scores propagate the weakest-link match confidence. A divergence computed over a Level-3 link carries lower weight than one over a Level-4 link in the severity calculation.

## 4g. Cross-channel circularity adjustment (must-fix #8)

**Pre-registered DAG** of channel interactions:

```
Government Assurance → PIB / annual report → Media coverage → Channel-5 complaints
Channel-5 complaints → Media coverage → Parliamentary question
CAG report → Media coverage → Channel-5 complaints
Court petition → Media coverage → Channel-5 complaints
```

**Pre-registered adjustment:** any Channel-5 complaint spike within 14 days of a major PIB release or CAG tabling on the same scheme is **downweighted in severity scoring** by a `media_independence_factor`:
- Within 7 days: factor = 0.4
- Within 7-14 days: factor = 0.6
- Beyond 14 days: factor = 1.0

**Critically: complaints within these windows are NOT excluded from cluster detection** (per Round-3 deepseek adjudication). Spatial clusters are robust to media echoes because media events distribute complaints broadly; the severity downweighting only affects escalation priority.

**Granger causality sensitivity test:** for each scheme-district pair, run Granger causality between Channel-4 (PIB volume) and Channel-5 (complaints). Schemes with bidirectional Granger causality reported separately with explicit independence caveat.

## 5. Adverse-signal composite (T+18 months)

For procedurally-closed action and budget assurances, the binary outcome is *"any later adverse signal"* — any of:

1. CAG performance audit observation on the same scheme + ministry pair
2. PAC raising the same / structurally similar issue in an action-taken report
3. Same-content parliamentary question (semantic similarity ≥ 0.85 in pre-registered embedding space) recurring in a later session
4. Ministry extension request to CGA on a structurally-similar later assurance
5. Signal-1 or Signal-2 cluster active on the named scheme at T+18 mo in the citizen-complaint channel — **only if cluster passes reporting-propensity-adjusted analysis** (see §4b)
6. Material press / civil-society reportage of non-implementation (soft signal, separately tabulated)

The primary composite uses signals 1–5. Signal 6 is reported separately.

## 6. Train / test split

(See §4d for blocked temporal validation.)

- **T_freeze:** date to be locked at Week 22 (~2024-12-31 expected)
- **Train split:** LS17 sessions 1-8
- **Validation split:** LS17 sessions 9-17
- **Test split:** LS18 sessions 1-N
- **Future track:** assurances with closure dates in (T_freeze, present); pre-register predictions and score in a follow-up note

## 7. Models compared

Pre-registered baselines (all must be beaten on test split for H1 to succeed):

1. **Single-channel oracle:** each of the 5 channels alone
2. **Naïve majority vote** across channels
3. **Truth-discovery baseline** (Yin / Pasternack-class implementation)
4. **Typology-blind variant** of the primary model
5. **Fixed-effects baseline:** ministry × year × topic + assurance age + committee status
6. **BYM2 sensitivity variant** of Signal 2 (per Round-3 deepseek attack — sensitivity, not primary)

Primary model: 5-channel incentive-asymmetry resolver with learned channel-bias magnitudes (signs pre-registered), temporal-lag features, 7-axis institutional-ecosystem state, two-signal corruption topology with reporting-propensity adjustment + scheme-exposure offsets, two-layer escalation matrix.

## 8. Sample size targets

- **Total corpus (action + budget):** ≥ 4,000 assurances post-typology filter
- **Test split:** ≥ 800 assurances
- **Manual audit sample (substantive fulfillment):** 300 assurances stratified by typology × ministry × divergence-score quartile; Cohen's κ ≥ 0.65 target
- **Legal-expert escalation review:** 250 escalation recommendations stratified by signal × scale × severity; **Cohen's κ ≥ 0.6 target** (replaces v0.2 raw 70% — must-fix #5)
- **ER gold standard:** 300–500 manually-linked cross-channel records, stratified
- **Ontology calibration:** 200 manually-labeled assurance fragments for the 8-class classifier; κ ≥ 0.70

## 8a. Output framing — locked

Every recommendation emitted by the framework uses the form:

> *"Pattern P matches institutional signature S at scale L. Severity s. Forum F is recommended for investigation; eligibility predicates [satisfied / partially satisfied / require legal review]. Routing class: [routed / candidates-only / legal-review-required]. Confidence c."*

Strings "is corruption" / "is corrupt" / "engaged in corruption" never appear. Aggregation locked at `(designation × geographic-unit × scheme × time-window)`. No employee-ID resolution.

## 9. Stopping / kill criteria

- If Week-2 kill-gate fails (<30/100 manually-traced assurances trace cleanly across 4 govt channels): **hard pivot** — abandon this pre-registration; consider ipaidabribe-only or RTI-precedent paper
- If after data acquisition < 2,000 action/budget assurances are tractable: **descope** to 3 ministries
- If channels 1 + 2 acquisition succeeds but channels 3 + 4 fail completely: **descope** to a 2-channel ablated paper
- If exposure denominators (§4c) unavailable for ≥ 3 of 6 schemes: **drop** affected schemes; re-stratify to 3–4 schemes
- If κ < 0.4 on legal-expert escalation validation: **downgrade** escalation matrix to exploratory, restate paper scope
- If reporting-propensity covariates explain > 50% of Channel-5 variance: **downgrade** Channel-5 from primary to secondary evidence

## 10. What does NOT change after pre-registration

- Channel set (the 5 channels)
- Typology class definitions
- 8-class ontology
- Sign of each channel's bias
- Forum predicate table in escalation matrix (the eligibility layer)
- Definition of adverse-signal composite (signals 1–5)
- Train / validation / test split rule
- Manual audit κ thresholds
- FDR control method
- Severity score formula
- Output framing language

## 11. What MAY change after pre-registration

- Magnitudes of channel biases (learned)
- Magnitudes of reporting-propensity covariate coefficients (learned)
- Specific embedding model used for semantic similarity (declared in paper)
- Stratification details of manual audit (subject to data availability)
- Soft signals like press / civil-society reportage (exploratory)
- Preference scoring function in escalation matrix Layer 2 (calibrated)

## 12. Public artifacts

To be released alongside paper:

- Anonymized assurance-channel evidence graph (provenance-linked)
- Code for typology classifier + 8-class ontology classifier (open source)
- Code for divergence resolver (open source)
- Code for Signal 1 / Signal 2 detectors with NegBin + offset (open source)
- Reporting-propensity hierarchical Bayes implementation (open source)
- Escalation matrix predicate table + JSON schema (open source)
- Manual-audit annotation guidelines
- 300 manual-audit κ values + disagreement notes
- 250 legal-expert κ values + disagreement notes
- 300-500 ER gold-standard records (anonymized)
- Quarterly-update protocol for the deployable civic-tech dashboard
- Disclosure ladder + harm-review protocol

## 13. Conflicts of interest, ethics, and IRB

- Sole author, no funding, no Indian-institution affiliation
- All data sources are public; no personally-identifiable information about citizens or officials beyond what is already published
- No IRB required for analysis of public government documents under standard guidance; explicit note documenting this
- I Paid a Bribe terms-of-use verified Week 1 for research use
- Manual coders + legal expert compensated at market rates; no coercion, anonymized output
- Right-of-response protocol: any ministry / department named in a public output is notified 30 days before release

---

## Signature line

Lock author + date when filed publicly.

---

## Provenance

- v0.1 (4-channel Assurances only, locked 2026-05-11 morning) → superseded
- v0.2 (5-channel + 2-signal + escalation matrix, user sharpening) → superseded
- v0.2.1 (symptom-checker framing + epidemiology Signal 2) → superseded
- **v0.3** (full red-team consolidation per brainstorm session 8d544d39; 8 must-fix attacks addressed; BYM2 demoted to sensitivity; two-layer escalation matrix; Cohen's κ replaces raw agreement; reporting-propensity hierarchical model; scheme-exposure offsets; temporal-stability test; entity-resolution 5-level taxonomy; assurance ontology; cross-channel circularity DAG) — current
