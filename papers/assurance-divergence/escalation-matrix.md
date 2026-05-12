# Constitutional-Channel Escalation Matrix — v0.3 (two-layer refactor)

> Pre-registered routing from detected pattern → constitutional body authorized to act. **Two-layer architecture: eligibility gates (statutory predicates) → preference scoring (only among eligible forums).** Locked before model training. Validated via Cohen's κ ≥ 0.6 against independent legal-expert review of 250 stratified cases.

**Status:** DRAFT v0.3 — to be locked at end of Week 21, before legal-expert review in Week 24.

---

## Output framing — locked

Every recommendation emitted by the framework uses this exact form:

> *"Pattern [pattern-id] matches institutional signature [signal-type] at scale [scale]. Severity score [s]. Forum [F] is recommended for investigation; eligibility predicates [satisfied / partially satisfied / require legal review]. Routing class: [routed / candidates-only / legal-review-required]. Confidence [c]."*

Never *"is corruption."* Never names an employee by ID. Aggregation is to `(designation × geographic-unit × scheme × time-window)`.

Three first-class output categories:

1. **routed** — eligibility predicates satisfied, single forum preference clear
2. **candidates-only** — multiple eligible forums, no clear preference
3. **legal-review-required** — eligibility ambiguous on available facts

## Layer 1 — Eligibility gates

For each candidate forum *F* and pattern *P*:

```
ELIGIBLE(F, P) = True iff
  jurisdiction(F) ⊇ actor_class(P)
  ∧ subject_matter(F) ⊇ pattern_type(P)
  ∧ territorial_nexus(F) satisfied for P
  ∧ statutory_thresholds(F) satisfied for P
  ∧ alternative_remedies_exhausted(F) for P  [if required]
  ∧ consent_or_sanction(F) satisfied for P    [if required]
```

If any predicate is `unknown` (cannot be determined from available facts), the forum is marked `eligibility-uncertain` and the pattern routes to `legal-review-required`.

### Forum-by-forum predicate table

| Forum                         | Required predicates                                                       | Excluded actors / contexts                      | Statutory anchor                              | Output language                       |
| ----------------------------- | ------------------------------------------------------------------------- | ----------------------------------------------- | --------------------------------------------- | ------------------------------------- |
| **CVC**                       | Central public servant; vigilance angle (irregularity / abuse of office)  | State-only actors; non-vigilance grievances     | CVC Act §8                                    | "vigilance referral candidate"        |
| **Lokpal of India**           | Covered public functionary (Group A/B/C central + ministers + members of Parliament) + corruption allegation under PC Act | Excluded categories per Lokpal Act §14; non-corruption matters | Lokpal & Lokayuktas Act, 2013 §20 | "Lokpal-eligible pattern"        |
| **State Lokayukta**           | State public servant within state jurisdiction + corruption allegation    | Central actors; non-state matters               | State Lokayukta Acts (vary)                   | "Lokayukta-eligible pattern"          |
| **CAG performance audit**     | Fiscal / accounting / audit trail / public-expenditure pattern            | Purely individual grievance; criminal matter    | CAG (DPC) Act, 1971 + Art. 149-151            | "audit-risk pattern"                  |
| **PAC action-taken**          | CAG-prior observation + parliamentary mandate                             | Non-audit issues; pending audit                 | Rules of Procedure, Lok Sabha + RS            | "PAC follow-up candidate"             |
| **District Magistrate / state vigilance officer** | Single-actor / single-unit pattern at local scale | Cross-state, multi-ministry, criminal-conspiracy patterns | Civil services rules + state vigilance manuals | "local administrative referral"     |
| **High Court Article 226**    | Territorial nexus + rights or legal duty + adequate-alternative-remedy doctrine | Adequate alternative remedy exists; no rights/legal-duty hook | Constitution of India, Art. 226 | "writ-review candidate"               |
| **Supreme Court PIL Art. 32** | National / systemic rights issue + maintainability                        | Private grievance; matters available before HC; not fundamental right | Constitution of India, Art. 32 | "PIL-screening candidate" *(advisory only)* |
| **CBI**                       | Cognizable offence + DSPE consent + legal trigger (court referral / state consent / central-government order) | No consent; no cognizable offence; political restrictions | Delhi Special Police Establishment Act, 1946 | "CBI-legal-trigger required" *(advisory only)* |
| **Parliamentary standing committee** | Systemic policy implementation pattern + mandate-fit committee     | Individual case; criminal matter                | Parliamentary committee rules                 | "standing-committee referral"         |

### Predicate evaluation: rule-based, not learned

Per the Round-3 brainstorm decision (deepseek Disagreement 3 accepted): predicates are a **deterministic lookup table**, not a learned model. They are derived from the statutory anchors listed and locked at pre-registration. Changes between pre-registration and paper publication are reported as exploratory.

## Layer 2 — Preference scoring (among eligible forums only)

For patterns with multiple eligible forums, severity-weighted preference selects the single most appropriate forum:

```
preference(F | ELIGIBLE(F, P)) = 
    f(forum_specificity(F, P), 
      severity(P), 
      institutional_authority(F, P),
      exhaustion_compliance(F, P))
```

The preference function favors:

- Forums with the most specific jurisdiction over the pattern type
- Higher institutional authority for higher severity (e.g., Lokpal over DM for severity ≥ 6.0)
- Forums that have not already failed the alternative-remedies exhaustion test
- Forums whose statutory remedy is closest to the substantive harm

The function is calibrated on the training split and reported with full coefficients in the paper.

### Rare-route advisory rule

**CBI and Supreme Court PIL recommendations are never independently emitted by the framework.** They are flagged advisory-only and require explicit legal-review escalation by a human operator. This is two things at once:

- A legal safeguard (the framework cannot trigger CBI investigation or SC writ petition automatically)
- A statistical-power decision (collapses validation to 5 routable destinations: DM/Vigilance, State Lokayukta, CVC, Lokpal, CAG/PAC — where stratified validation at ~50 cases per route is statistically tractable)

## Severity score (Signal 1 + Signal 2 unified, with all v0.3 adjustments)

```
severity = log10(adjusted_complaint_rate / per_capita_base_rate)
         × log10(scheme_outlay_in_crore + 1)
         × temporal_persistence_months / 12
         × signal_confidence
         × media_independence_factor
```

Component definitions:

- **adjusted_complaint_rate** = `complaint_count / (scheme_exposure × reporting_propensity_factor)` — uses scheme-specific denominator (sanctioned houses for PMAY, ration cards for NFSA, job cards for MGNREGA, etc.) AND reporting-propensity-adjusted residual from the hierarchical Bayesian first stage.
- **per_capita_base_rate** = within-state, within-scheme baseline.
- **scheme_outlay_in_crore** = current-year scheme outlay from Union Budget outcome documents.
- **temporal_persistence_months** = number of consecutive months the cluster has been active.
- **signal_confidence** = Bayesian posterior on signal-type classification (Signal 1 vs Signal 2 vs noise), incorporating entity-resolution confidence level (must be ≥ 3 of 5 to enter severity calc).
- **media_independence_factor** = `1.0` if no major PIB release on the same scheme within the prior 14 days; downweighted to `0.6` if within prior 14 days; downweighted to `0.4` if within prior 7 days (per Channel-4 ↔ Channel-5 circularity adjustment).

## Severity thresholds (pre-registered)

| Geographic / pattern scale                          | Severity threshold (τ) | Eligible forum class                       |
| --------------------------------------------------- | ---------------------- | ------------------------------------------ |
| Single ward / GP / FPS (Signal 1)                   | τ₁ = 2.5               | DM / departmental vigilance officer        |
| Block / multi-ward (Signal 1)                       | τ₂ = 3.5               | State Vigilance Commission                 |
| District-wide (Signal 1)                            | τ₂.₅ = 4.5             | State Lokayukta                            |
| State-wide single ministry (Signal 1 or 2)          | τ₃ = 5.5               | CVC + ministry secretary                   |
| Named senior public servant pattern (any scale)     | τ_lokpal = 6.0         | Lokpal of India                            |
| Multi-state single scheme (Signal 2)                | τ₄ = 4.0               | Parliamentary standing committee           |
| Multi-state + financial irregularity (Signal 2)     | τ₄.₅ = 5.0             | CAG performance audit referral + PAC       |
| Multi-state + criminal threshold (₹X crore proxy)   | τ_cbi = 6.5 (advisory) | CBI advisory-only flag                     |
| Pattern persistent ≥ 2 electoral cycles             | τ_court = 5.5          | High Court writ candidate; SC PIL advisory |

τ thresholds calibrated on training split such that ~80% of test split lands in "no escalation recommended" bucket. Locked at pre-registration; modifications reported as exploratory.

## Validation protocol

### 250 expert-reviewed cases

Sampled stratified by:
- Signal type (Signal 1 / Signal 2 / mixed): 100 / 100 / 50
- Geographic scale: ward / block / district / state / multi-state
- Severity quartile: Q1 / Q2 / Q3 / Q4

### Reviewer

Single independent Indian legal expert with public-administration / constitutional-law specialization (≥ 5 years experience required). Compensation: market-rate fixed fee. The expert reviews:

- Pattern description (sanitized — no PII)
- Severity score
- Geographic scope
- Available facts (actor class, scheme, ministry, temporal pattern)

Independently selects:

1. Which forum(s) are *eligible* under the predicate table (multi-select)
2. Which forum is *preferred* if multiple eligible

### Agreement metric — Cohen's κ, NOT raw agreement

Per Round-3 deepseek Attack #3 / Round-3 Attack #5 (κ critique): **the 70% raw agreement target from v0.2.1 is replaced with Cohen's κ ≥ 0.6.**

- **Primary metric:** Cohen's κ on the *preferred forum* match (single-class agreement)
- **Secondary metric:** Cohen's κ on the *eligibility-set* match (multi-label, calculated as average per-forum κ)
- **Per-forum κ:** reported separately for each of the 5 routable destinations
- **Adjacent-forum half-credit:** framework-preferred = State Lokayukta, expert-preferred = CVC → counts as 0.5 match in the raw agreement breakdown, but the κ uses strict class match

### Failure modes pre-registered

- κ < 0.4 on primary metric → escalation matrix downgraded from "mechanism design contribution" to "exploratory analysis"; paper must restate scope
- κ < 0.2 → matrix removed from paper, deferred to Paper B in series
- Per-forum κ < 0.3 for a specific forum → that forum's predicates re-examined and reported as a separate finding

### Disagreement taxonomy

Disagreements between framework and expert are categorized:

1. **Eligibility disagreement** — expert sees a different eligibility set
2. **Preference disagreement** — expert agrees on eligibility but prefers a different forum
3. **Severity disagreement** — expert reads severity differently
4. **Routing-class disagreement** — framework says routed, expert says legal-review-required (or vice versa)

Each disagreement type is reported with its own κ and analyzed for systematic patterns.

## Why the President of India is not a terminus

The President of India is constitutionally largely ceremonial. Citizens can and do petition Rashtrapati Bhavan, but operationally:

- President's Secretariat receives the petition
- Forwards to PMO public grievance cell, which forwards to the relevant ministry
- Rarely to never investigates directly

Lokpal of India (operational 2019) is the constitutional ceiling for senior-public-servant corruption. Supreme Court PIL (Article 32) is the constitutional ceiling for rights-based challenges. CAG + PAC is the financial-irregularity ceiling. The matrix terminates there.

If the framework's user (citizen, NGO, journalist) wishes to file with the President's Secretariat regardless, that is their constitutional prerogative — but it is not the *technical* recommendation.

## Legal disclaimer (rehearse — symptom-checker framing)

> *"This framework is a population-scale symptom checker for Indian public-service-delivery failures, not a diagnostic tool. It identifies statistical patterns in publicly-reported citizen complaints and parliamentary-channel divergence (the symptoms) and recommends which constitutional body has the institutional authority to investigate (the specialist referral) — subject to a pre-registered eligibility-gate layer that respects statutory and constitutional jurisdiction. All findings of corruption are reserved for the constitutional bodies named — the framework does not, and cannot, adjudicate corruption. As with any symptom checker: a referral is not a diagnosis, false positives are an accepted cost of useful triage, and no individual is named at employee-ID resolution. Aggregation is to designation × geographic-unit × scheme × time-window. The authors disclaim any imputation of misconduct against any individual."*

## Disclosure ladder

Tiered access to framework outputs (per GPT-A5 attack on retaliation / governance risk):

1. **Internal research artifact** — during build, only authors see outputs
2. **Expert-review-only routing memo** — Months 5–6, legal experts review for validation
3. **Civil-society / legal-aid partner briefing** — post-paper, structured release
4. **Public aggregate report** — only after harm review; suppress clusters below k-anonymity
5. **No publication** for small-area clusters below complaint-count + beneficiary-denominator threshold

Right-of-response protocol: any ministry / department named in a public output is notified 30 days before release with the specific finding, and can submit a response that is published alongside.

## Public artifacts at paper submission

- The locked predicate table (this file) + machine-readable JSON schema
- 250-case validation results with κ values + disagreement taxonomy
- The severity-score implementation as open source
- Anonymized audit log of the dashboard's first 100 recommendations
- Reviewer disagreement notes + adjudication

## What this matrix is NOT

- Not a citizen-direct-action tool
- Not a substitute for due process
- Not an enforcement mechanism
- Not a learned classifier (predicates are a deterministic lookup)
- Not a guarantee of forum competence — only an eligibility filter + preference ranking among eligible forums

## Open design questions (to be resolved by Week 22 pre-registration lock)

- Whether to expand the predicate table for state-specific Lokayukta variations (15 distinct State Lokayukta Acts)
- Whether the framework should expose all eligible forums or only top-1 preference (lean: expose eligible set + top-1, let user pick)
- Whether severity-score components should be exposed to the user (yes — transparency requirement)
- Whether "candidates-only" should default to all eligible or top-3 (lean: top-3)
