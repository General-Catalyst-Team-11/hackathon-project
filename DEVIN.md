# DEVIN.md: rules for every Devin session on this repo

Team 11, Health Frontier NYC hackathon. Submission: this repo by 1:00 PM Saturday, Dec 5, 2026; 3-minute demo at 1:15 PM.

Read `PROJECT.md` before starting. It holds the demo story, the three risk vectors, the data contract and the timeline.

## 1. Non-negotiable

1. **Synthetic patients only.** Never add real patient data. Every screen that shows a patient carries a "Synthetic data" label.
2. **Facility data:** CMS fields are real and public; cite CMS and the measurement period wherever a CMS value appears. Capability fields (languages, specialty services, payers, open beds) are synthetic: label them "Synthetic, for demonstration". Never invent a facility attribute outside `data/synthetic/snf_capabilities_synthetic.csv`.
3. **Rules first, AI second.** Code decides what is a finding. The model only extracts facts with exact quotes and judges intent. A model quote that is not an exact substring of its document is dropped. No evidence, no finding.
4. **Missing information is named, never guessed.**
5. **A human approves everything.** The app never changes a medication or a placement.
6. **Pull requests only.** Never push to `main`, never force-push, never merge your own pull request. One task per session, one pull request per task.

## 2. Do not change without the clinician's sign-off

- `engine/rules.json` (tiers, communication, facility thresholds)
- `med_engine/tables.py` (drug classes, interactions, allergy map, risk context, severities)
- Any `expected_findings.json` (answer keys) or `data/synthetic/**/patient_record.json`
- Severity levels or finding types

If a task seems to need one of these, stop and say so in the pull request instead of changing it.

## 3. Repo map

| Path | Owner | What |
| --- | --- | --- |
| `med_engine/` | Eshan | Medication engine: rules, `judge()` intent step, diagnosis risk context. Output `output/<id>.medication.json` with `findings` and `tasks` |
| `engine/` | John | Model on Modal, extraction with verified quotes, monitoring and facility rules, pipeline that merges all findings |
| `scoring/` | Eshan | Scorers against answer keys |
| `tests/` | Eshan | Fixture tests |
| `app/` | Shiv | Care manager app v1 (`app/`) and two-role transfer portal (`app/portal/`, run `python3 -m app.portal.server --port 8877`) |
| `docs/clinical_rules.md`, `data/synthetic/` | Rex | Clinical rules, patients, answer keys, synthetic capabilities |
| `docs/market_research.md` | Eshan | One-page market research brief (to create) |
| `data/cms/` | | Real public CMS data; do not edit by hand, re-pull with `scripts/pull_cms.py` |

Oscar joins Saturday and owns demo reliability and QA across the repo.

## 4. Gate: run before opening any pull request

```
python3 -m unittest discover -s tests
python3 -m med_engine.run data/synthetic/patient_record.json
python3 scoring/score.py data/synthetic/expected_findings.json output/SYN-001.medication.json
python3 -m engine.pipeline data/synthetic/patient_record.json --raw-extraction engine/fixtures/SYN-001_raw_extraction.json --medication-findings output/SYN-001.medication.json
python3 -m engine.score out/SYN-001/findings.json data/synthetic/expected_findings.json --vectors monitoring facility
```

Also run `python3 scoring/score_all.py` (medication for all 5 patients).

**Baseline on SYN-001:** medication 5 of 5, monitoring and facility 4 of 4, 0 false flags, 0 extras, 0 unverifiable quotes, all tests pass. Paste the scores into every pull request. A pull request that lowers a score or adds a false flag does not merge; explain any change in the numbers.

## 5. Output contract

`out/<id>/findings.json` is what the app reads: `findings` (one schema for all vectors: `id`, `vector`, `subtype`, `type`, `concerns`, `stages`, `severity`, `explanation`, `evidence` [source + exact quote], `missing_information`, `review_status`, optional `risk_factors`), `tasks` (checklist items such as the lisinopril resume check), `tiers`, `facilities`, `facility_alternatives`. Do not rename fields without updating the app and both engines in the same pull request.

## 6. Writing style for anything a judge or user reads

Plain operational language. Lead with the point. Exact numbers. No em dashes, no exclamation points, no intensifiers. Name risks and limits plainly.

## 7. Open items (as of Fri Dec 4, 8:45 PM)

- App v1 and transfer portal merged (PR #9, PR #13). Portal draft follow-ups in `app/portal/flow.py` need Rex's sign-off before the demo.
- Clinical rules: Rex's rules table merged in PR #10, including the reconciled test cases from PR #7. The shared decisions are recorded in `data/synthetic/patients/CLINICIAN_REVIEW.md`. Rex still needs to answer the per-patient plausibility questions before the team quotes those cases on stage.
- Modal: John is deciding and will record the go or no-go here by Friday wrap. Fallback is any OpenAI-compatible hosted endpoint (`LLM_BASE_URL`, `LLM_API_KEY`, `LLM_MODEL`; for the medication judge `JUDGE=openai JUDGE_URL JUDGE_MODEL`).
- Market research: Eshan leads the one-page brief in the existing market analysis session, due Sat 10:00 AM. Cite a source for every number.

### Handoff status

- Rex: status: TBD
- John: status: TBD
- Shiv: status: TBD
- Eshan: status: TBD
- Oscar (joins Saturday): status: TBD

## 8. Parallel sessions / file ownership

| Lane | Owns |
| --- | --- |
| Portal integration | Portal shell (`app/portal/index.html`, `portal.js`, `portal.css`), shared `portal-ui.js`, `server.py`, `flow.py`, and the transfer contract |
| Hospital | `app/portal/hospital.js` and `app/portal/hospital.css`: intake, facility comparison, and placement choice |
| SNF | `app/portal/snf.js` and `app/portal/snf.css`: receiving inbox, stage updates, and follow-ups |
| Timeline | `app/app.js` and `app/styles.css` |
| Design system | `app/design/*`, with one owner for shared assets |
| Engine and rules | Engine and rules changes. Keep the `findings.json` schema at 0.1 and stable across lanes. |

See [Shared data contracts](docs/contracts.md) for the transfer record and `findings.json` fields.

One session per lane and one pull request per session. Flag changes to the transfer fields in `flow.create` or `flow.view`, or to `findings.json`, in the PR title or description. Rebase unpushed work on `main` often and keep stacks shallow. For published branches, merge `main` rather than force-pushing. Use a unique portal `--port` and `--store` per session.
