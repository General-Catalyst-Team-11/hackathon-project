# Implementation plan: accepted clinical rules

For the engineer (`engine/`), Eshan (`med_engine/`, `scoring/`) and the product manager (`app/`). Source of truth: `docs/clinical_rules.md`. Values live in `engine/rules.json`; accepted rules not yet coded are under `pending_implementation` there.

## Already done in this change

- Severity: lost stop dates for high-alert classes raise to high; opioids join the high-alert set (`med_engine/rules.py`). F3 answer key set to high. Two risk context tests updated to the new base severity. Gate: 31 tests pass; SYN-001 medication 5 of 5, monitoring and facility 4 of 4, 0 false flags.
- `engine/rules.json` v1.0: every coded rule tagged with its clinical rule id.

## Order of work

Ordered by what the demo shows first, then by effort. Each step lists its acceptance check. Run the `DEVIN.md` gate after every step; no step may lower a score or add a false flag.

| # | Rule | Owner | Change | Acceptance check | Size |
|---|---|---|---|---|---|
| 1 | Facility roll-up, FAC-3 | Engineer | `facility_findings`: count fit flags; 1 = medium, 2 or more = high; `qrp_ppr_vs_national` Worse is high alone | Central Queens stays high (3 fit flags). A test facility with only DTC Worse comes out medium | 30 min |
| 2 | FAC-1 block with override | Engineer + app | `facility_alternatives` excludes SFF; the facility card shows "Excluded: Special Focus Facility" and an override with a required reason | The one SFF in NYC metro never appears as an alternative; override is recorded locally | 30 min |
| 3 | C-6 interpreter | Engineer | Communication facts gain `interpreter` (qualified, in_person_staff, family, none, unknown). Flag when a caregiver's preferred language is not English and an update in the stage has interpreter family, none or unknown | SYN-001 day 4: still one communication finding (F8), with interpreter named as missing information. No new finding at discharge | 45 min |
| 4 | C-2 caregiver recorded and notified | Engineer | Check name, relationship, phone in the patient profile and a caregiver communication at hospital discharge | SYN-001: no flag (DOC-06 daughter by phone). Remove the phone from a copy: one medium flag | 30 min |
| 5 | C-4 numeric triggers, T1-c cutoffs, T1-a moderate assist | Engineer | Extraction returns vital values (BP, SpO2, oxygen) and a `moderate_assist` mobility level; rules apply the thresholds in `pending_implementation` | SYN-001 day 4 stays Tier 2; SYN-003 is Tier 1 at both stages (oxygen); SYN-004 is Tier 1 at discharge (moderate assist) and Tier 2 on day 4 (minimal assist) | 1 h |
| 6 | T1-b, T1-d | Engineer | Add cognition level `delirium_active` and wound level `complex` to the extraction prompt and tier rules | SYN-005 (stage III sacral ulcer) reaches Tier 1 if its answer key says so; SYN-001 unchanged | 45 min |
| 7 | C-1 handoff checklist | Engineer | New communication finding type `handoff_incomplete` at hospital_discharge, listing each missing element | SYN-001: no flag (all 5 elements in DOC-06). Any test patient missing a stop date: one flag naming it | 1 h |
| 8 | C-5, C-7 | Engineer | Low-severity flags from communication dates and an SBAR fact kind | No change to SYN-001 scores (both low; add to answer key as optional) | 30 min |
| 9 | Communication flags UI | Product manager | `docs/communication_flags_ux.md`: severity tokens, receiving facility "Family updates due" list, blocked step-down banner, caregiver phone view in Spanish | Keyboard-only run through the day 4 alert; 375 px phone view with no horizontal scroll; every badge has icon and word | 2 h |

Steps 1 to 3 and 9 are the demo set. Steps 4 to 8 are worth doing only if the 9:30 PM checkpoint is met.

## Data contract additions

- Communication fact: optional `interpreter` (enum above).
- Monitoring fact: cognition level `delirium_active`; wound level `complex`; vitals may carry `systolic`, `diastolic`.
- Finding: communication findings add `owner` (discharging_facility, receiving_facility) and `audience` (care_manager, snf_staff, caregiver) so the app can route one flag to three views. Do not rename existing fields (`DEVIN.md` section 5).

## Tests to add (`tests/`)

- One success case per new rule on a SYN-001 variant, one case that must not flag, and one with the input missing (must name missing information, not flag or guess).
- Permission boundary for the app: the caregiver view renders only findings with `review_status` = approved.

## Risks

- Extraction may not return the new levels reliably from the open-weight model; keep the fixture path working so the demo runs offline.
- Every new flag is a chance for a false flag on the 4 test patients; score all 5 with `scoring/score_all.py` after PR #7 merges.
