# Week 1 Validation Checklist — v0.5 (Zenodo ship target)

> The Week-1 kill-gate for [v0.5-scope.md](./v0.5-scope.md). Until these items resolve, no further work is committed. They decide whether the paper exists.
>
> v0.5-scoped: 4 government channels, Signal 2 on scheme MIS deltas only. Channel 5 + Signal 1 + reporting-propensity covariates moved to v1.0 ([roadmap.md](./roadmap.md)). This makes the Week-1 surface smaller than the v0.3 ambitious version.

---

## 1. Committee on Government Assurances PDFs (Channel 1)

- [ ] Visit [sansad.in](https://sansad.in) → Lok Sabha → Committees → Committee on Government Assurances
- [ ] Download 5 CGA reports, one per year, LS17 (2019, 2020, 2021, 2022, 2023)
- [ ] Confirm each is parseable as text (not a scanned image). If scanned, OCR adds time → replan
- [ ] Repeat for Rajya Sabha CGA reports
- [ ] Note format consistency across years

**Time:** ~60 minutes

## 2. PIB + ministry annual reports (Channel 2)

- [ ] Visit [pib.gov.in](https://pib.gov.in) — confirm archive search works on ministry + date range
- [ ] Test bulk-fetch via search or RSS for one ministry × 1 year
- [ ] Visit 2-3 ministry websites; verify annual reports are downloadable PDFs
- [ ] Note rate limits and any IP-blocking signals

**Time:** ~45 minutes

## 3. CAG performance audits + PAC reports (Channel 3)

- [ ] Visit [cag.gov.in](https://cag.gov.in)
- [ ] Download 3 recent performance audit reports across different ministries
- [ ] Note PDF-table extraction quality — audit paras need to be extractable as structured records
- [ ] Visit Lok Sabha + Rajya Sabha committee report archives; confirm PAC action-taken reports downloadable
- [ ] Identify whether scheme-name normalization is feasible

**Time:** ~45 minutes

## 4. Follow-up parliamentary questions (Channel 4)

- [ ] Visit [sansad.in](https://sansad.in) → Questions
- [ ] Confirm question text + ministry response is downloadable in bulk
- [ ] Note question-id linking — is there a key that connects a question to follow-ups?
- [ ] Test scrape feasibility on 2-3 questions

**Time:** ~30 minutes

## 5. End-to-end manual trace — THE KILL-GATE

The single most important step in v0.5's Week 1.

- [ ] Pick **one specific Government Assurance** from a 2021 or 2022 CGA report — ideally an action or budget commitment about a scheme with a concrete deadline
- [ ] Trace it manually through all 4 channels:
  1. Committee disposal record (what does CGA say?)
  2. PIB + ministry annual report (what does the ministry claim?)
  3. CAG audit (any later observation on the same scheme?)
  4. Follow-up parliamentary questions (did MPs raise the same topic later?)
- [ ] Write down what you see. Did the channels say different things? How different?
- [ ] **Repeat for 9 more assurances** (10 total). If divergence is visible in even 4-5 of them, v0.5 exists.

**Time:** 2–3 hours. The most important hour of the next 6 weeks.

## 6. Scheme MIS dashboard accessibility (Signal 2 substrate)

Signal 2 in v0.5 runs on **scheme MIS deltas** (not citizen complaints). Verify the dashboards Signal 2 needs:

- [ ] **PMAY-G:** sanctioned-vs-completed deltas per GP — [pmayg.nic.in](https://pmayg.nic.in) → reports → state-wise sanctioning + completion
- [ ] **PMAY-U:** sanctioned-vs-completed per ULB — [pmay-urban.gov.in](https://pmay-urban.gov.in)
- [ ] **NFSA / PDS:** offtake variance per FPS — [Annavitran](https://annavitran.nic.in) FPS-level offtake
- [ ] **MGNREGA:** FTO delay per GP — [nrega.nic.in](https://nrega.nic.in) → reports → FTO/payment delay

For each: note granularity (district vs GP/ward), frequency (monthly vs annual), bulk-download feasibility.

**Time:** ~60 minutes

## 7. Scheme-specific exposure denominators

For each scheme above, verify the pre-registered denominator is accessible (used as offset in Kulldorff scan):

- [ ] **PMAY-G:** sanctioned houses per GP — from PMAY-G dashboard
- [ ] **PMAY-U:** sanctioned houses per ULB
- [ ] **NFSA / PDS:** ration cards per FPS (state Food & Civil Supplies departments)
- [ ] **MGNREGA:** active job cards per GP

Note: if 2+ scheme denominators are inaccessible, drop those schemes from primary; re-stratify to 2 schemes.

**Time:** ~45 minutes

## 8. Substrate setup

- [ ] Create namespace `india-accountability-routing-v0.5` in YantrikDB
- [ ] Seed it with the 10 manually-traced assurances as the initial corpus
- [ ] Tag each with typology class (action / budget / information / consideration)
- [ ] Attach pilot exposure denominators per scheme

**Time:** ~30 minutes

---

## Outcome decision tree (v0.5)

| Result of step 5 + steps 6-7                                              | Decision                                                |
| ------------------------------------------------------------------------- | ------------------------------------------------------- |
| ≥ 6/10 traced cleanly with visible divergence AND ≥ 3 schemes have MIS access + denominators | **Proceed** with v0.5 6-week plan                |
| ≥ 6/10 traced but only 2 schemes have MIS data                           | **Descope** to 2 schemes; proceed                       |
| 3–5/10 traced cleanly                                                    | **Descope** to 2-3 ministries; reduce corpus            |
| < 3/10 traced cleanly                                                    | **Hard pivot** to CAG-recurrence-only sub-paper         |
| Committee PDFs are scanned images, OCR needed                            | Add 3-5 days to schedule; proceed                       |
| PIB or sansad.in blocks scraping                                         | Manual + RA-assisted; reduce corpus scope               |
| ≥ 4 schemes' MIS dashboards block bulk access                            | **Drop Signal 2**; ship 4-channel divergence only       |

## Communication after kill-gate

Post a one-page status update with:
- The 10-assurance trace summary
- The scheme-MIS-access summary
- The proceed/descope/pivot decision
- Updated timeline

This is the v0.5 commit gate — beyond it, the 5 remaining weeks lock in.
