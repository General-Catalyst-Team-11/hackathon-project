# Post-Acute Transitions Risk Engine

**Choose a skilled nursing facility that can carry out the care plan, and agree on what needs to happen before the patient leaves the hospital.**

A hospital-to-SNF transfer can look complete on paper while a medication stop date gets lost, the receiving team cannot provide the monitoring a patient needs, or a caregiver never hears what changed. Those gaps can lead to complications, avoidable readmissions, and higher episode costs. A bed and a star rating don't answer the discharge nurse's most important question: *Can this team safely take over this patient's care?*

**The stakes:** In [a 2010 *Health Affairs* study of 2006 Medicare claims](https://pmc.ncbi.nlm.nih.gov/articles/PMC2826971/), 23.5% of beneficiaries discharged from a hospital to a SNF were readmitted directly from the SNF within 30 days, costing Medicare $4.34 billion that year. More recently, [MedPAC's March 2026 report](https://www.medpac.gov/wp-content/uploads/2026/03/Mar26_Ch7_MedPAC_Report_To_Congress_SEC.pdf) put the median facility's risk-adjusted rate of potentially preventable readmissions at 10.7% for 2023–2024. The same report puts 2024 spending by fee-for-service Medicare and its beneficiaries on SNF services at $31 billion. That's total SNF spending, not the cost of readmissions; the two readmission figures measure different things and don't establish a trend.

Team 11's Health Frontier NYC hackathon prototype pairs a **transition risk engine** with a **two-sided placement portal**. Our agents help discharge nurses carry the right information across the handoff: what changed, what still needs confirmation, and what the receiving team is being asked to take on. Hospital teams review the risks and send a referral to eligible facilities. SNF nurses decide whether to accept provisionally and return an adapted care plan. In the marketplace, placement is recorded only after the hospital nurse approves that plan.

> **Prototype:** Synthetic patients and simulated placement. No real orders, beds, or transfers are changed. We have not measured an effect on readmissions or costs.

## How agents help nurses with the handoff

- **Prepare the referral.** An extraction model pulls candidate facts from the record. The engine verifies the source quotes and applies rules to surface risks and follow-up tasks. The hospital's scripted review assistant shows the discharge nurse why a risk was flagged, what's missing, and where to record a proposed mitigation.
- **Work through the handoff together.** The portal's scripted assistants prompt the hospital and SNF teams to confirm who will own follow-up. When a receiving nurse accepts provisionally, the SNF plan adapter drafts changes for that facility. For example, it can ask the receiving team to confirm an interpreter instead of assuming one is available. The hospital nurse reviews and approves or denies the draft; the agent does not decide.
- **Check what reached the caregiver.** In the separate day-4 Handoff Witness demo, an optional model helps draft a bilingual call brief and proposes which checklist items the conversation covered. Rules check what was said and by whom; the nurse resolves uncertain items and signs off before the demo saves the call record.

**Next:** In the proposed placement exchange, the assistant would also surface what blocks a confident comparison and suggest the next step, such as confirming facility capacity or asking about caregiver availability. These are prompts for nurses, not autonomous outreach or approvals.

## What it does

| Risk check | What the team can see and act on |
| --- | --- |
| **Medication safety** | Reconciles structured medication lists across stages and checks for unintended omissions, duplicate therapy, missing stop dates, and interactions. A documented intentional hold can become a follow-up task rather than a discrepancy. |
| **Monitoring and communication** | Assigns a stage-specific monitoring tier, from licensed nurse assessment at least every 12 hours (Tier 1) to daily check-ins (Tier 2) or check-ins two or three times a week (Tier 3). An open communication gap can block a proposed step-down, and the engine names missing information such as caregiver supervision. |
| **Facility fit** | Checks staffing and outcomes against the patient's needs and surfaces capability gaps. Hard flags, such as CMS Special Focus status, an abuse warning, a one-star overall rating, or documented unavailability of a required service in the demo data, exclude a facility from marketplace broadcast. A high fit score is not a clinical recommendation or a bed reservation. |

- **Hospital workspace:** Review risks, source quotes, and mitigation tasks. Broadcast to up to three eligible recommended SNFs with reported demo availability. Review returned plans and approve one or deny an individual plan without closing the other offers.
- **SNF workspace:** Review a fit-ranked referral inbox, the risks, and the proposed monitoring and mitigation plan. Reject with a reason or accept provisionally. With a model configured, the assistant drafts a facility-specific plan from the hospital assessment, nurse input, and receiving facility profile. Without a model, or if the request fails, the portal uses a rules-based draft; for example, it asks the SNF to confirm interpreter availability rather than assuming language access.

## Why trust the workflow?

- **Evidence before decisions.** The extraction model proposes structured facts. Code checks that a quote appears verbatim in its cited document before the fact reaches the rules. Structured medication lists remain authoritative for orders. Deterministic rules produce the findings, tiers, and placement exclusions.
- **A draft is not an authorization.** The plan adapter filters citations against a known evidence set. A valid quote is not proof that a draft action is appropriate, and uncited draft text is not verified. The receiving nurse must respond and the hospital must approve before the marketplace records placement. The assistants do not place patients or change orders.
- **Unknown does not mean safe.** The portal distinguishes unscored checks from negative findings and labels synthetic capabilities separately from public CMS measures. An interpreter, specialist, or bed shown in the demo still needs confirmation in any real workflow.

## Demo walkthrough

1. **Hospital:** Start with **SYN-001**, a synthetic patient recovering from hip fracture repair. Open the seeded patient or use **Refresh** under **Epic live feed · FHIR** to reassess the bundled record. Despite the feed label, this is a simulation, not an Epic connection. Open **Risk Profile** and inspect the medication evidence and mitigation tasks, then review the monitoring tier and facility fit in the placement section.
2. **Send the referral:** Choose **Send to SNF marketplace**. The hospital queue moves from **Needs new discharge** to **Tasks pending from SNF nurse**.
3. **SNF:** Switch to **SNF nurse**, select **Central Queens Rehab & Nursing Center**, and open the referral. Select **Review and accept transfer**, then **Accept provisionally**. Inspect the draft's request to confirm interpreter availability for the caregiver who prefers Spanish. The portal shows this adjustment offline; a configured model can draft a fuller plan with actions, owners, timing, and missing information.
4. **Hospital:** Open the patient under **Awaiting SNF placement** and choose **Approve plan**. The portal records **Placed in SNF** and closes competing offers as **Placed elsewhere**. To demonstrate the other path, deny the plan with a reason; the other offers stay open. **Reset demo** restores the seeded cases.
5. **Optional follow-through:** In the separate care-manager timeline, open **SNF day 4 alert** to see a proposed monitoring step-down blocked by a communication gap. In **Handoff Witness**, review the scripted Spanish caregiver call and its evidence, then save the nurse-reviewed record to see the communication gate clear without dismissing open medication concerns. These are separate demos, not a live feed from the portal.

## Architecture

```text
Synthetic record: documents + structured medication lists
  -> shared extraction (cached model response or bundled fixture)
  -> fact shape and exact-source quote validation
  -> deterministic medication, monitoring/communication, and facility rules
     (facility rules also read public CMS metrics and synthetic capabilities)
  -> findings and follow-up tasks -> care timeline / portal risk review

Portal: referral -> provisional SNF response -> adapted draft -> hospital decision
                       draft = optional model + citation filtering, or rules fallback
```

The portal runs on a local Python HTTP server and persists demo transfer state in JSON. The timeline reads generated `findings.json`; its reviews stay in the browser. Handoff Witness is a separate local caregiver-call prototype. The frontends use HTML, CSS, and JavaScript without a build step. See [data contracts](docs/contracts.md), [clinical rules](docs/clinical_rules.md), and [engine setup](engine/README.md).

## Quickstart

Run these commands from the repository root with **Python 3.10+**. No package install, model credentials, or external service is needed for the offline SYN-001 portal and timeline.

### Two-role transfer portal

```sh
LLM_BASE_URL= python3 -m app.portal.server --port 8877
```

Open <http://localhost:8877/>. The portal seeds SYN-001 and SYN-002 and stores state in `out/portal/transfers.json`. Pass `--store out/portal/fresh-demo.json` with a new filename to keep your current demo state intact. SYN-001 has a bundled extraction; SYN-002 shows a partial assessment offline, with medication findings and a notice of which checks were not scored.

To try model-backed plan drafting, configure `LLM_BASE_URL`, `LLM_API_KEY`, and `LLM_MODEL` for a compatible endpoint and run the same server command **without** the `LLM_BASE_URL=` prefix. See the [engine setup](engine/README.md) for provider details. Use synthetic records only.

### Standalone timeline

```sh
python3 -m engine.pipeline data/synthetic/patient_record.json --raw-extraction engine/fixtures/SYN-001_raw_extraction.json
python3 -m http.server 8765 --bind 127.0.0.1
```

Open <http://localhost:8765/app/>. The first command generates `out/SYN-001/findings.json`; serve the repository root so the timeline can load it. Stop each server with Ctrl+C.

### Handoff Witness

```sh
python3 -m app.witness.server
```

Open <http://localhost:8899/>. It can use a local Ollama model. Without one, a labeled keyword matcher proposes coverage for care changes only; it does not verify teach-back or caregiver supervision. See the [app guide](app/README.md) for model settings and local storage details.

## Repo layout

| Path | Contents |
| --- | --- |
| `app/portal/` | Hospital and SNF workspaces, transfer state and marketplace actions, and care-plan drafting |
| `app/`, `app/witness/`, `app/design/` | Standalone timeline, caregiver-call demo, and shared clinical UI components |
| `engine/` | Extraction and verification, monitoring and facility rules, CMS lookup, pipeline, and fixture scoring |
| `med_engine/` | Medication reconciliation, safety rules, and follow-up tasks |
| `scoring/`, `tests/` | Planted-finding scorecards and automated regression tests |
| `data/cms/`, `data/synthetic/`, `scripts/` | Public CMS extracts, synthetic fixtures and answer keys, and data preparation scripts |
| `docs/`, `PROJECT.md`, `DEVIN.md` | Clinical rules and product briefs, original hackathon plan, and contributor gate |

## Data and privacy

- **No real patient data.** Demo records and answer keys are synthetic. Some test records were seeded from [Synthetic Hospital](https://github.com/sparkcpark/synthetic_hospital) (MIT; Copyright (c) 2026 sparkcpark). See the [fixture catalog](data/synthetic/README.md).
- **Real CMS data, simulated operations.** The [public CMS snapshot](data/cms/README.md) covers 439 NYC-area nursing homes and 80 home health agencies. It is not a live inventory. Facility names and CMS measures are real; language access, service capabilities, and bed availability used in the demo are synthetic, not claims about any named facility. The portal uses a small demo facility set.
- **Local demo, not a clinical system.** Portal roles are demonstrations, not authenticated clinical roles. Thresholds are prototype values, not clinical standards. A configured model endpoint receives input for drafting or extraction; never point this prototype at a real patient record.

## Testing and evaluation

```sh
JUDGE=stub LLM_BASE_URL= python3 -m unittest discover -s tests
JUDGE=stub python3 scoring/score_all.py
# After generating timeline findings above:
python3 -m engine.score out/SYN-001/findings.json data/synthetic/expected_findings.json --vectors monitoring facility
```

The fixture scorecards check planted findings, not clinical performance. On the bundled cases, the medication scorer catches **11/11** planted findings across five synthetic patients, with no false flags, extras, or unverifiable quotes. The SYN-001 monitoring/facility scorer catches **4/4** planted findings with no must-not-flag hits and reports four findings outside the answer key: one inpatient tier and three communication findings before SNF day 4. See the full [contributor gate](DEVIN.md#4-gate-run-before-opening-any-pull-request).

## Roadmap

- **Placement exchange:** Extend the existing two-sided offers into the [Option A exchange](docs/marketplace-option-a.md): show the hospital, patient, and facility constraints behind each fit verdict, compare offers, and suggest the next action. The brief and sample hospital personas exist; the proposed ranking and screens are not the current workflow.
- **After placement:** Extend the agreed plan into admission, day-4 reassessment, and the handoff home. The timeline and caregiver-call demos show parts of this today; the marketplace does not surface the admission and day-4 controls.
- **Before a clinical pilot:** Validate rules and monitoring tiers with clinicians; establish authenticated role-based access, auditing, and data handling; integrate with real referral and records systems; then evaluate turnaround time, safety follow-through, and readmission outcomes. These are proposed priorities, not deployed capabilities.

## Hackathon provenance

Team 11, Health Frontier NYC, December 4–5, 2026. Before kickoff, the team prepared the concept and plan, public CMS data pulls and preparation scripts, one synthetic demo patient and its answer key, four Synthetic Hospital seeds with overlays, and synthetic facility capability data. The engines, extraction, apps, additional test cases, and evaluation were built during the event. See [the original project plan](PROJECT.md) for the initial scope.
