# Build brief: Placement marketplace, Option A (Exchange)

Recreate **Option A · Exchange** from the design canvas as working screens in the transfer portal. Hospitals post referrals to the marketplace, skilled nursing facilities (SNFs) answer with an offer and an adapted plan, and the hospital compares offers and approves one. A placement agent reads hospital, patient and SNF **persona profiles** to rank offers, surface risk and suggest the next best action.

- **Visual reference:** design canvas "Placement Marketplace Options", row A for the hospital (*A · Marketplace landing*, *A · Agentic patient profile*, *A · Persona index*) and the "Option A · SNF view" row for the facility (*A · SNF · Marketplace landing*, *A · SNF · Evaluate a patient*, *A · SNF · Our facility persona*): https://claude.ai/artifact/GQPzPtQyFpcmL4cmSPiEY9 (private until shared from its Share menu).
- **Design system:** use the clinical design language from **PR #20** ("Clinical design language: tokens, components, icons, live gallery", merged): `app/design/tokens.css`, `app/design/components.css`, `app/design/icons.js`, rules in `app/design/README.md`, live gallery at `/design/` on the witness server. PR #30 moved the timeline and portal onto it, and **PR #44 renamed the components to the shadcn/ui set** (`.button`, `.badge`, `.alert`, `.table`, `.radio-group`, `.sheet`). Use the class names in the current `app/design/README.md`; this brief uses them.
- **Builds on:** PR #33 (hospital landing, four statuses, marketplace broadcast), PR #35 (provisional SNF acceptance with adapted plan, hospital approval, fit scores, placement agent), PR #39 (SNF-side LLM care-plan adaptation in `placement_agent.adapt()`) and PR #46 (SNF view: ranked referral list in status sections with a sidebar). All are merged. Do not rebuild them; extend them.
- **House rules:** `DEVIN.md` applies (synthetic data only, rules first and AI second, a human approves everything, pull requests only, run the gate).

## Who, trigger, outcome

- **User:** hospital discharge nurse (primary); SNF admissions nurse (secondary, same screens in the SNF role).
- **Trigger:** a patient needs placement, or offers have arrived.
- **Outcome:** the nurse approves one SNF's plan with every reason visible and cited; the agent has named anything missing that blocks a confident ranking.

## What already exists (do not change behavior)

| Piece | Where | Keep |
|---|---|---|
| Discharge statuses | `flow.discharge_status()` | `needs_new_discharge`, `tasks_pending_from_snf_nurse`, `awaiting_snf_placement`, `placed_in_snf`, with the labels already used on the hospital landing |
| Offer states | `server.py` marketplace actions | `pending`, `provisional` (plan proposed), `accepted`, `rejected`, `plan_denied`, `withdrawn`, `placed_elsewhere` |
| Broadcast | `send-marketplace`, `withdraw-marketplace` | Up to 3 eligible facilities from `flow.marketplace_candidates()` (available, no hard flags) |
| SNF response | `accept-transfer`, `reject-transfer` | Acceptance creates a draft plan via `placement_agent.adapt()`, never a placement |
| Hospital decision | `approve-plan`, `deny-plan` | Only approval places; competing offers become `placed_elsewhere`; denial excludes that SNF |
| Fit | `placement_agent.fit(match)` | `{score, reasons}` from hard flags, fit concerns, availability and reported beds |
| Messages | `profile["placement_messages"]` | Scripted hospital/SNF agent messages per offer |

## New contracts

### 1. Persona profiles

One read-only JSON shape per persona, assembled by a new `app/portal/personas.py`. Every parameter carries its value, its **source**, and its **effect** on matching. Missing values stay `null` with `"status": "missing"`; never infer them.

```json
{
  "persona": "patient",
  "id": "SYN-001",
  "parameters": [
    {"key": "tier", "label": "Monitoring tier", "value": 1, "source": "rules_engine", "evidence": ["DOC-05", "DOC-06"], "effect": "filter"},
    {"key": "caregiver_language", "label": "Caregiver language", "value": "Spanish", "source": "patient_profile", "effect": "fit_flag"},
    {"key": "caregiver_supervision", "label": "Caregiver can supervise at home", "value": null, "status": "missing", "source": "chart", "effect": "gate"}
  ]
}
```

| Persona | Parameters (minimum) | Source |
|---|---|---|
| **Hospital** | target discharge date; episode accountability (TEAM hip fracture); qualified-SNF rule for the 3-day waiver (3 stars or more, TEAM episodes only); max distance from family; plan changes need approval | `data/synthetic/hospital_personas.json` (exists, synthetic). Hospital names match `placement_agent.DEMO_REFERRALS`. The 5 mi distance is `"status": "placeholder"`: show it as "Placeholder, team to set" in the persona index until the team decides |
| **Patient** | monitoring tier; mobility; high-alert medications; needed programs (wound, respiratory, IV, dialysis); caregiver language; caregiver can supervise; home area | Patient record + engine findings (`flow.view()` already exposes the summary, risks and tier) |
| **SNF** (one per facility) | adjusted RN hours; discharge to community vs national; special focus, abuse icon, 1 star; staff languages and interpreter access; programs; open beds | `data/cms/snf_nyc_metro.csv` (real, cite with period) + `data/synthetic/snf_capabilities_synthetic.csv` (label "Synthetic, for demonstration") |

`effect` values: `filter` (excludes a facility), `fit_flag` (allowed with a nurse's reason), `rank` (orders what remains), `gate` (blocks a later step until known). Thresholds come from `engine/rules.json`; do not add new clinical thresholds without the clinician (`DEVIN.md` section 2).

### 2. Next best actions

Extend `app/portal/agents/placement_agent.py` with `next_actions(profile, personas) -> list`. **Deterministic first**: generate actions from offer states and missing persona values; a model may only reword the `reason`, validated against the evidence.

```json
{"id": "contact-335838", "kind": "contact_facility", "title": "Contact New York Center for Rehab",
 "reason": "Capacity not reported, so it can't be ranked.", "target": {"ccn": "335838"},
 "evidence": [{"source": "snf_capabilities_synthetic.csv", "quote": "beds_open_today: (blank)"}], "requires_human": true}
```

| `kind` | When it appears | What the button does |
|---|---|---|
| `approve_plan` | An offer is `provisional` and has no hard flag | Opens the approval sheet (existing `approve-plan`) |
| `contact_facility` | A candidate SNF has a missing persona value that blocks ranking (beds, programs) | Opens a drafted message; logs a placement message; no external send |
| `update_plan` | A provisional plan proposes an adjustment, or a verified risk has a mitigation task | Opens the proposed plan change for the hospital nurse to accept or edit (new hospital action; today only the SNF role has `amend-plan`) |
| `send_marketplace` | Status `needs_new_discharge` and at least one eligible candidate | Existing `send-marketplace` |
| `ask_caregiver` | A patient persona `gate` value is missing | Drafts the question for the family update call |

Order: `approve_plan`, then blockers (`contact_facility`, `ask_caregiver`), then `update_plan`. At most 3 shown per patient.

### 3. API

| Route | Returns |
|---|---|
| `GET /api/personas?patient=SYN-001` | `{hospital, patient, snfs: [...]}` for the patient's referral and candidate facilities |
| `GET /api/personas/index` | Parameter dictionary for the persona index screen (key, label, persona, source, rule, effect) |
| existing `GET /api/portal` | Add `next_actions` and `fit_verdict` to each profile view |

`fit_verdict` maps the existing `fit()` output to words for the UI (keep `score` as a secondary number):

| Condition | Verdict badge |
|---|---|
| hard flag present | `critical` "Excluded" (only shown with override) |
| no hard flags, no concerns, beds reported | `confirmed` "Strong fit" |
| concerns present | `review` "N flags" |
| beds not reported | neutral "Can't rank: capacity unknown" |

## Screens

All three are routes in the portal, built only from `app/design` classes. Each view has **one** `.button-default` (filled) button. Status is always icon + word + colour, using the shared vocabulary in `icons.js` (`STATES`) and `finding-pills.js`.

### Screen 1: Marketplace landing (hospital role)

| Area | Build with | Content |
|---|---|---|
| App bar | `.app-bar` | Title "Placement marketplace"; role `.radio-group` with native radios (Hospital / SNF); `.button-link` "Personas"; `.badge.badge-outline` "Synthetic data" |
| Glance strip | `.glance.chrome` | Week label `.badge`; `.badge.review` "N plans waiting for your approval"; `.next` with the top agent line ("2 offers for Elena Ruiz are ready to compare") |
| Header | `.t-large-title`, `.button.button-default.button-lg.button-pill` | "Referrals and offers"; primary action "Send a patient to the marketplace" |
| Counts | `.stats > .stat` | One tile per discharge status; `review` style for awaiting approval, `confirmed` for placed |
| Board | 4 columns (grid), `.card` per patient | Columns = the 4 statuses. Card: name, Tier `.badge.critical`, age and reason, need `.badge`s (from patient persona), offer rows in a nested `.group` (facility, offer state, `fit_verdict`). The awaiting-approval card gets an accent outline and "Compare offers" |
| Empty column | `.card.empty` | "No placements yet · Approved plans land here with the admitting facility" |
| Market activity | `.group > .row` | From `placement_messages` and offer state changes, newest first, with time |

### Screen 2: Agentic patient profile

| Area | Build with | Content |
|---|---|---|
| App bar | `.app-bar` | Back link "Referrals", patient name, synthetic badge |
| Glance strip | `.glance.chrome` | Tier `.badge.critical`, "74 · hip fracture repair · Astoria", status `.badge`, caregiver and language |
| Offers table | `.card` + `.scroll-area` > `table.table` (`.table-header`, `.table-row`, `.table-head[scope]`, `.table-cell`) | One column per offer or candidate. Rows: status, fit verdict, adjusted RN hours (CMS), discharge to community (CMS), staff languages (synthetic), plan changes proposed, actions. The agent-suggested column gets an accent tint |
| Actions row | `.button` | Suggested offer: `.button-default` "Approve this plan" (opens the review sheet); others: `.button-secondary` "Decline" (requires a reason, uses `deny-plan`); missing capacity: `.button-outline` "Ask about beds" (`contact_facility`) |
| Risks | `.group > .row` with severity badges (`finding-pills.js`) | Verified risks and tasks that travel with the patient, each with its quote and document |
| Agent rail | sticky `.card` aside | "Placement agent"; persona `.badge`s (Hospital · Patient · N SNF personas); `.alert.info` recommendation sentence; "Next best actions" `.group` from `next_actions`; footnote "The agent suggests; you approve. Every reason links to its CMS field or chart quote." |
| Approval | `dialog.sheet` with `.sheet-header`, `.sheet-content`, `.sheet-footer` (pattern from the Handoff Witness review sheet) | Summary of the chosen offer and plan changes, nurse name, "Approve plan" with in-sheet progress; server enforces as today |

### Screen 3: Persona index

| Area | Build with | Content |
|---|---|---|
| Header | `.t-large-title` | "What every offer is matched on" and one sentence |
| Ranking strip | `.card` with `.badge`s and chevrons | `1 · Hard filters` → `2 · Fit flags` → `3 · Rank`, each with its parameters in one line |
| Three columns | 3 × `.group` | Hospital, Patient (for the selected patient), Skilled nursing facility. Each row: label, `row-sub` with "source · effect", trailing value; missing values as `.badge.review` "Missing" |
| Footnote | `.t-footnote.secondary` | CMS fields are public with their measurement period; capabilities are synthetic; thresholds are team-set demo values |

## SNF view

The same marketplace from the receiving facility. It is **not an inbox**: it is a marketplace landing, like the hospital's, tuned to the SNF's job: find the patients it can safely support who also fit its business criteria, then answer with an offer and an adapted plan. The hospital still decides.

- **User:** SNF admissions nurse or director, for one facility (the existing facility selector from PR #46). The canvas uses Queens Boulevard Extended Care (CCN 335791).
- **Trigger:** patients are in the marketplace, or the facility's capacity changes.
- **Outcome:** the facility sends an offer (a provisional acceptance with an adapted plan) for the patients it can best support, with every reason cited.

### What exists for the SNF (keep)

| Piece | Where | Keep |
|---|---|---|
| Facility selector, ranked list in status sections, right sidebar workspace | `app/portal/snf.js`, `portal-ui.js` (PR #46) | Layout, focus behavior, iPad overlay |
| Accept / reject with reason, synthesis, call script, plan amendments | `accept-transfer`, `reject-transfer`, `draft-call`, `finish-call`, `amend-plan` | Unchanged |
| Adapted plan on acceptance | `placement_agent.adapt(match, profile, risks, tasks, reason)` (PR #39, LLM with deterministic fallback, evidence-verified) | Unchanged; the offer screen shows its output |
| Fit for this facility | `profile["receiving_fit"]` from `placement_agent.fit()` | Kept as the clinical-support input below |

### New: two-question ranking

The SNF list today sorts by one fit score. Replace the sort, not the sections, with two answers per patient:

| Question | Built from | Values shown |
|---|---|---|
| **Can we support them?** (`can_support`) | Patient persona needs vs this facility's SNF persona: tier vs RN hours, needed programs vs capabilities, caregiver language vs staff languages and interpreter access, open beds. Reuses `fit()` hard flags and concerns | `yes` (`.badge.confirmed` "Yes"), `with_plan` (`.badge.review` "With a plan": a gap an adapted plan can close, such as an interpreter), `gap` (`.badge.review` "N gaps"), `no` (hard filter, e.g. a needed program is missing) |
| **Fits our criteria?** (`criteria_fit`) | Patient persona vs the facility's business criteria (below) | `yes`, `unknown` (e.g. payer not in the referral: `.badge` "Payer?"), `watch` (e.g. readmission risk factors), `no` (payer not accepted) |

Rank order: `can_support` first (`yes` > `with_plan` > `gap`), then `criteria_fit` (`yes` > `unknown` > `watch`), then the existing fit score. **Criteria rank; they never hide a patient the facility can safely support**, so the marketplace does not cherry-pick easy or well-paying patients. Patients with `can_support: no` move to a collapsed "Can't support" section with the reason.

### New: SNF business criteria (persona extension)

Add a `criteria` block to the SNF persona, from a new synthetic file `data/synthetic/snf_business_criteria.json` keyed by CCN for the three demo facilities (335472, 335791, 335838). Payers come from the existing capabilities CSV; the rest are placeholders the facility sets.

| Parameter | Value for 335791 | Source | Effect |
|---|---|---|---|
| Payers accepted | Medicare, Medicare Advantage, Medicaid | `snf_capabilities_synthetic.csv` (`accepts_medicaid`, `accepts_medicare_advantage`; Medicare assumed for all SNFs in the demo) | `criteria_fit` |
| Programs we want to fill | wound, respiratory, stroke rehab | new file, `"status": "placeholder"` | rank |
| Tier 1 admissions per day | 2 | new file, placeholder | rank (`watch` when reached) |
| Hold a bed for an open offer | until 17:00 local | new file, placeholder | shown on the offer |
| Readmission risk | show, don't filter | new file | adds risk factors (e.g. heart failure, lives alone) as `watch`, never excludes |

Patient payer is not in the current synthetic records, so `criteria_fit` will usually be `unknown` and the agent's first action is to ask the hospital. Do not invent a payer.

### New: privacy before approval

Until the hospital approves the facility's offer, the SNF sees **initials, age, sex, needs and risks**, not the full name or records (today the SNF view shows `patientName(profile)`). After approval the name, packet and arrival time unlock. This is a product decision for the team; if rejected, keep today's behavior and drop this rule.

### Screen 4: SNF marketplace landing

| Area | Build with | Content |
|---|---|---|
| App bar | `.app-bar` | "Placement marketplace"; role `.radio-group` (Hospital / SNF, SNF checked); `.button-link` "Our criteria"; `.badge.badge-outline` "Synthetic data" |
| Glance strip | `.glance.chrome` | Facility name `.badge`; `.badge.confirmed` "2 beds open"; `.badge.review` "Beds last reported Dec 4" when not reported today; `.next` with the top agent line ("D.R. is your strongest match: wound program, Spanish staff, Tier 1 capacity") |
| Header | `.t-large-title`, `.button.button-default.button-lg.button-pill` | "Patients seeking placement"; primary "Review best match" |
| Filter | `.radio-group` | Best match / Can support / Our programs / All |
| Patient cards | 2-column grid of `.card` | Initials, age and sex, condition, Tier, a nested `.group` with two rows: "Can we support them?" (reason + `can_support` badge) and "Fits our criteria?" (reason + `criteria_fit` badge); `.button-outline` "Review and make an offer". The best match card gets an accent outline |
| Capacity rail | `.card` + `.stats` | Beds open, beds held by open offers, `.button-sm` "Update"; footnote that hospitals can't rank stale beds |
| Criteria rail | `.card` + `.group` | Payers, programs to fill, Tier 1 admissions left today; link "Edit" to Screen 6 |
| Our offers rail | `.card` + `.group` | Existing offer sections (waiting on hospital, admitting) condensed; names unlock on approval |

### Screen 5: Evaluate a patient

Extends the existing sidebar workspace; can open full width.

| Area | Build with | Content |
|---|---|---|
| Glance strip | `.glance.chrome` | Tier, initials/age/condition, caregiver language; `.next` "Name and records unlock when the hospital approves our offer" |
| Needs vs us | `.scroll-area` > `table.table` | Rows: each need (wound care, nurse every 12 hours, family language, open bed, program we want to fill, dementia or other judgement items, payer). Columns: what we offer, source (CMS with period / our profile, synthetic / referral), verdict badge (Fits / Your call / Unknown) |
| Risks that come with them | `.group > .row` with severity badges | Verified findings and tasks for this patient, e.g. SYN-005: insulin glargine reduced 24 → 12 units after lows (do not resume home dose), metformin hold with resume condition, cefpodoxime stop date |
| Our adapted plan | `.card` + `ul.group.checklist` (`data-state="suggested"`) | Output of `placement_agent.adapt()`; each item cites its source; optional note to the hospital (`.textarea`); `.button-default` "Send offer with this plan" (existing `accept-transfer`); `.button-secondary` "Decline with a reason" (existing `reject-transfer`); footnote "Sending holds 1 bed. Nothing is placed until the hospital approves." |
| Agent rail | `.card` | `.alert.info` one-line verdict; next best actions for the SNF (below) |

SNF next best actions (deterministic, same contract as `next_actions`): `ask_hospital` (payer or other `unknown` criteria), `decide` (a "Your call" need such as memory care), `update_beds` (beds not reported today), `send_offer` (when `can_support` is `yes` or `with_plan`).

### Screen 6: Our facility persona

| Area | Build with | Content |
|---|---|---|
| Header | `.t-large-title`, `.button-default` "Save changes" | "How we're matched" |
| Stale data alert | `.alert.review` | Shown when beds were not reported today |
| Public record | `.group` (read-only) | From `snf_nyc_metro.csv` with period: overall, staffing and short-stay ratings; adjusted RN hours and weekend RN; discharge to community vs national; preventable readmissions vs national; turnover; certified beds. For 335791: 4 stars, staffing 3, short-stay 5, RN 0.75 (weekend 0.84), 62.41% better than national, readmissions no different, turnover 38.5%, 280 beds, data as of 2026-11-01 |
| What we offer | `.group` with `.switch` rows | Open beds (with last reported date), staff languages and interpreter access, programs (wound, respiratory, stroke rehab, IV, memory care, dialysis). Synthetic, facility-reported |
| Our criteria | `.group` | The business criteria table above; placeholders labeled "Placeholder, facility to set"; `.group-footer` "Criteria rank patients; they never hide a patient we can safely support." |

## Data rules

- Real CMS values only, with period: Central Queens adjusted RN 0.36, discharge to community 30.86% (worse); Queens Boulevard 0.75 and 62.41% (better); New York Center 1.30 and 47.04% (no different). Read them from the CSVs, never hard-code.
- Capabilities, languages and beds: synthetic, labeled on screen.
- Patients: synthetic only, `(synthetic)` beside names where the page shows them outside the banner.
- Missing is shown as missing and turned into an action, never guessed.

## Safety and authorization

- The server owns every write. Only `approve-plan` places a patient; the agent never calls write actions on its own.
- Next best actions are suggestions with `requires_human: true`. A "Contact facility" action drafts and logs; it sends nothing outside the demo.
- Share the minimum with facilities before an offer is accepted (no name or date of birth in drafted messages).
- Any model wording is validated against the cited evidence and falls back to the deterministic text on timeout or mismatch (as in `docs/hospital-agent.md`).

## Acceptance criteria

1. The landing shows the four status columns with SYN-001 under "Awaiting SNF placement" after one SNF accepts, and the glance strip names the waiting plan.
2. The profile compares every open offer with real CMS values and synthetic capabilities labeled; the column the agent suggests is tinted and gives its reason.
3. Approving a plan places the patient and closes competing offers (existing behavior); denying requires a reason.
4. `next_actions` for SYN-001 includes `approve_plan` for the strongest offer and `contact_facility` for a candidate with no reported beds; every action cites evidence.
5. `/api/personas?patient=SYN-001` returns all three personas; `caregiver_supervision` is `missing`, not guessed.
6. The persona index renders every parameter with source and effect, and matches `engine/rules.json` thresholds.
7. One filled button per view; status never by colour alone; keyboard path works; no horizontal page scroll at 375px except the offers table's own scroll box.
8. In the SNF role for Queens Boulevard (335791), patients are ranked by `can_support` then `criteria_fit`; a patient the facility can support is never hidden by a criteria value.
9. For SYN-005 at 335791, `can_support` is `yes` with memory care listed as "Your call", and `criteria_fit` is `unknown` because the payer is not in the referral; the agent's first SNF action is `ask_hospital`.
10. Sending an offer from Screen 5 uses the existing `accept-transfer` action, shows the `adapt()` plan with its sources, and holds one bed in the capacity rail; nothing is placed until the hospital approves.
11. Screen 6 shows the public record read-only from the CMS CSV with its period, and labels every placeholder criterion "Placeholder, facility to set".

## Tests to add (`tests/test_portal.py`, new `tests/test_personas.py`)

- Personas: values come from CSVs and the record; a blank capability yields `status: "missing"`; thresholds equal `engine/rules.json`.
- Next actions: `approve_plan` only for `provisional` offers without hard flags; `contact_facility` when beds are null; nothing for `placed_elsewhere` or `plan_denied` facilities; every action has evidence.
- Fit verdict mapping for each row of the table above.
- Permission boundary: the SNF role cannot read another facility's offer or call hospital actions (existing behavior stays green).
- SNF ranking: `can_support` from hard flags and capability gaps (respiratory therapy present but no memory care for SYN-003 at 335791 gives `gap`); `criteria_fit` is `unknown` when payer is missing and never `no` without a recorded payer; criteria never remove a supportable patient from the list.
- Business criteria load from `data/synthetic/snf_business_criteria.json`; placeholders keep `"status": "placeholder"`; payers match the capabilities CSV.
- Privacy before approval (if the team keeps that rule): the SNF view returns initials, not the name, until `approve-plan` succeeds for that facility.

## Gate (DEVIN.md section 4)

Run every command in `DEVIN.md` section 4 and paste the scores into the pull request. Baseline: medication 11 of 11 across all patients, monitoring and facility 4 of 4 on SYN-001, 0 false flags. Check the three screens in headless Chrome at desktop width and 375px.

## Out of scope

Real facility messaging or bed APIs, prices or payment terms (this is not a price auction), new clinical thresholds, Option B's cross-patient action queue (a later step), and changes to the engines, rules or answer keys.
