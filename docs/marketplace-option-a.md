# Build brief: Placement marketplace, Option A (Exchange)

Recreate **Option A · Exchange** from the design canvas as working screens in the transfer portal. Hospitals post referrals to the marketplace, skilled nursing facilities (SNFs) answer with an offer and an adapted plan, and the hospital compares offers and approves one. A placement agent reads hospital, patient and SNF **persona profiles** to rank offers, surface risk and suggest the next best action.

- **Visual reference:** design canvas "Placement Marketplace Options", row A (artboards *A · Marketplace landing*, *A · Agentic patient profile*, *A · Persona index*): https://claude.ai/artifact/GQPzPtQyFpcmL4cmSPiEY9 (private until shared from its Share menu).
- **Design system:** use the clinical design language from **PR #20** ("Clinical design language: tokens, components, icons, live gallery", merged): `app/design/tokens.css`, `app/design/components.css`, `app/design/icons.js`, rules in `app/design/README.md`, live gallery at `/design/` on the witness server. PR #30 already moved the timeline and portal onto it; follow the same imports.
- **Builds on:** PR #33 (hospital landing, four statuses, marketplace broadcast) and PR #35 (provisional SNF acceptance with adapted plan, hospital approval, fit scores, ranked SNF inbox, placement agent). Both are merged. Do not rebuild them; extend them.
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

| Condition | Verdict pill |
|---|---|
| hard flag present | `critical` "Excluded" (only shown with override) |
| no hard flags, no concerns, beds reported | `confirmed` "Strong fit" |
| concerns present | `review` "N flags" |
| beds not reported | neutral "Can't rank: capacity unknown" |

## Screens

All three are routes in the portal, built only from `app/design` classes. Each view has **one** filled button. Status is always icon + word + colour, using the shared vocabulary in `icons.js` (`STATES`) and `finding-pills.js`.

### Screen 1: Marketplace landing (hospital role)

| Area | Build with | Content |
|---|---|---|
| App bar | `.app-bar` | Title "Placement marketplace"; role `fieldset.segmented` (Hospital / SNF); plain link "Personas"; `.badge-synthetic` |
| Glance strip | `.glance.chrome` | Week label pill; `pill review` "N plans waiting for your approval"; `.next` with the top agent line ("2 offers for Elena Ruiz are ready to compare") |
| Header | `.t-large-title`, `.btn.btn-filled.btn-capsule.btn-large` | "Referrals and offers"; primary action "Send a patient to the marketplace" |
| Counts | `.stats > .stat` | One tile per discharge status; `review` style for awaiting approval, `confirmed` for placed |
| Board | 4 columns (grid), `.card` per patient | Columns = the 4 statuses. Card: name, Tier pill, age and reason, need pills (from patient persona), offer rows in a nested `.group` (facility, offer state, `fit_verdict`). The awaiting-approval card gets an accent outline and "Compare offers" |
| Empty column | `.card.empty` | "No placements yet · Approved plans land here with the admitting facility" |
| Market activity | `.group > .row` | From `placement_messages` and offer state changes, newest first, with time |

### Screen 2: Agentic patient profile

| Area | Build with | Content |
|---|---|---|
| App bar | `.app-bar` | Back link "Referrals", patient name, synthetic badge |
| Glance strip | `.glance.chrome` | Tier pill, "74 · hip fracture repair · Astoria", status pill, caregiver and language |
| Offers table | `.card` + semantic `<table>`, horizontal scroll under 760px | One column per offer or candidate. Rows: status, fit verdict, adjusted RN hours (CMS), discharge to community (CMS), staff languages (synthetic), plan changes proposed, actions. The agent-suggested column gets an accent tint |
| Actions row | `.btn` | Suggested offer: filled "Approve this plan" (opens the review sheet); others: gray "Decline" (requires a reason, uses `deny-plan`); missing capacity: tinted "Ask about beds" (`contact_facility`) |
| Risks | `.group > .row` with severity pills | Verified risks and tasks that travel with the patient, each with its quote and document |
| Agent rail | sticky `.card` aside | "Placement agent"; persona pills (Hospital · Patient · N SNF personas); `.banner.info` recommendation sentence; "Next best actions" `.group` from `next_actions`; footnote "The agent suggests; you approve. Every reason links to its CMS field or chart quote." |
| Approval | `dialog.sheet` (pattern from the Handoff Witness review sheet) | Summary of the chosen offer and plan changes, nurse name, "Approve plan" with in-sheet progress; server enforces as today |

### Screen 3: Persona index

| Area | Build with | Content |
|---|---|---|
| Header | `.t-large-title` | "What every offer is matched on" and one sentence |
| Ranking strip | `.card` with pills and chevrons | `1 · Hard filters` → `2 · Fit flags` → `3 · Rank`, each with its parameters in one line |
| Three columns | 3 × `.group` | Hospital, Patient (for the selected patient), Skilled nursing facility. Each row: label, `row-sub` with "source · effect", trailing value; missing values as `pill review` "Missing" |
| Footnote | `.t-footnote.secondary` | CMS fields are public with their measurement period; capabilities are synthetic; thresholds are team-set demo values |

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

## Tests to add (`tests/test_portal.py`, new `tests/test_personas.py`)

- Personas: values come from CSVs and the record; a blank capability yields `status: "missing"`; thresholds equal `engine/rules.json`.
- Next actions: `approve_plan` only for `provisional` offers without hard flags; `contact_facility` when beds are null; nothing for `placed_elsewhere` or `plan_denied` facilities; every action has evidence.
- Fit verdict mapping for each row of the table above.
- Permission boundary: the SNF role cannot read another facility's offer or call hospital actions (existing behavior stays green).

## Gate (DEVIN.md section 4)

Run every command in `DEVIN.md` section 4 and paste the scores into the pull request. Baseline: medication 11 of 11 across all patients, monitoring and facility 4 of 4 on SYN-001, 0 false flags. Check the three screens in headless Chrome at desktop width and 375px.

## Out of scope

Real facility messaging or bed APIs, prices or payment terms (this is not a price auction), new clinical thresholds, Option B's cross-patient action queue (a later step), and changes to the engines, rules or answer keys.
