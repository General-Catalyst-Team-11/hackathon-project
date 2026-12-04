# Project context: Post-Acute Transitions Risk Engine

Health Frontier NYC hackathon, Dec 4 to 5, 2026. Team 11. Submission: this repo by **1:00 PM Saturday**; 3-minute live demo at 1:15 PM.

The full working plan lives in the team's Claude doc ("Hackathon Build Plan: Post-Acute Transitions"). This file is the copy that travels with the code.

## Bottom line

We demo one synthetic patient moving from hospital to a skilled nursing facility (SNF) while a transition risk engine checks three things against each other: the medications, how closely the patient needs to be monitored (including whether the patient and family are kept informed), and whether the receiving facility can deliver that care. On SNF day 4 it catches new risks across all three and alerts the care manager.

- **Build:** three risk vectors on one shared findings format; the SNF nurse audio briefing; the day 4 alert.
- **Stretch:** caregiver page; home health agency options for the home path.
- **Pitch only:** personalized discharge video, full SNF search and ranking, the home transition.

**Primary user:** hospital care manager responsible for transitions of care.

## Demo story (3 minutes)

1. **0:00 to 0:25, the patient.** Synthetic patient, 74, lives alone in Astoria, Queens; hip fracture repair; planned discharge to Central Queens Rehab & Nursing Center. Care timeline with three risk lanes.
2. **0:25 to 1:05, discharge.** The engine fills all three lanes:
    - Medications: 3 discrepancies with source quotes; the intentional lisinopril hold becomes a task, not an error.
    - Monitoring: Tier 1 (nurse every 12 hours): blood thinner and opioid, cannot walk unassisted, lives alone.
    - Facility: Central Queens Rehab & Nursing Center (Maspeth) has 3 stars, so ratings alone look fine, but its adjusted RN hours are in the bottom quarter (0.36 per resident day) and it sends 30.9% of patients home, which CMS rates worse than national. Its staff speak English only, with a phone interpreter line, and the daughter prefers Spanish (synthetic). Two good fits are shown: Queens Boulevard Extended Care Facility (Woodside, 1.7 miles; 0.75 RN hours; 62.4% home, better than national; Spanish-speaking staff, synthetic) and New York Center For Rehabilitation & Nursing (Astoria, 0.6 miles; 5 stars; 1.30 RN hours; no open bed today, synthetic). The care manager approves and picks Queens Boulevard. CMS values cite CMS and the measurement period; synthetic values carry a "Synthetic, for demonstration" label on screen.
3. **1:05 to 1:35, handoff.** 20 seconds of the SNF nurse audio briefing.
4. **1:35 to 2:25, SNF day 4.** Bleeding-risk alert (ibuprofen on top of enoxaparin); re-score to Tier 2 with the caregiver question named as missing; communication gap (daughter not told of any day 4 change), which blocks the move home; lisinopril task overdue.
5. **2:25 to 3:00, how it works and why it is safe.** Architecture, eval scores, human approval, synthetic patients, public facility data. Close on the vision.

## Three risk vectors

All three follow one pattern: **AI extracts facts from documents with citations, plain rules make the call, AI explains it and names what is missing.** Every threshold is a team-set demo value, labeled in the app, and checked by the team's clinician.

**1. Medications.** Omissions, duplications, lost durations, interactions; intentional holds become checklist tasks.

**2. Monitoring tier.**

| Tier | Check-in cadence | Setting it points to |
| --- | --- | --- |
| 1 | Licensed nurse assessment at least every 12 hours | SNF |
| 2 | Daily check-in | Home with home health and a caregiver |
| 3 | 2 or 3 times a week | Home with outpatient follow-up |

Factors: mobility and self-care, cognition, caregiver availability, high-risk medications (blood thinners, insulin, opioids), wound care, vital sign stability, readmission risk. A missing factor is reported, never assumed.

**2a. Communication with the patient and family (sub-risk of monitoring).** Flags:
- A significant change with no documented update to the patient or caregiver within 24 hours.
- A high-risk item with no teach-back documented.
- No caregiver contact on file, or a caregiver not updated since admission.

A communication gap blocks a move down to Tier 2.

**3. Facility fit.** Can the receiving facility deliver the tier the patient needs?
- Hard flags: special focus facility, abuse warning icon, 1-star overall.
- Fit flags for a Tier 1 patient: adjusted RN hours in the bottom quarter of NYC metro (below 0.49 per resident day); short-stay outcomes worse than national.
- Context shown, not flagged: star ratings, turnover, fines, distance from family.
- Facilities are shown by real name, with CMS cited as the source and the measurement period. The app shows evidence, not a verdict.

### Matching parameters

| Kind | Fields | Source |
| --- | --- | --- |
| Staffing intensity | RN and total nurse hours per resident day (acuity adjusted), weekend RN hours, PT hours, turnover | CMS, real |
| Short-stay outcomes | Preventable readmissions, discharge to community, infections requiring hospitalization, falls with major injury, pressure ulcers, function at discharge | CMS, real |
| Transitions and medications | Medication list sent to next provider and to patient; medication review follow-up | CMS, real |
| Safety signals | Star ratings, abuse icon, special focus status, fines, infection control citations | CMS, real |
| Practical | Location, beds, ownership, chain, inside a hospital | CMS, real |
| Home health | Star rating, services offered, outcomes, ZIPs served | CMS, real |
| Language and capabilities | Staff languages, interpreter access, dialysis, IV therapy, wound care, respiratory therapy, ventilator, stroke rehab, bariatric, memory care, payers, open beds | **Synthetic, for demonstration.** Generated for all 439 facilities (`data/synthetic/snf_capabilities_synthetic.csv`), fixed values for the 3 demo facilities. Labeled synthetic on every screen |

These are not in public data, so the team decided to manufacture them for the demo and label them synthetic. Pitch line: ratings are public; capabilities, language and beds come from facility intake systems, the next integration.

## Workstreams

| Workstream | Owner | Delivers |
| --- | --- | --- |
| 1. Clinical rules and test patients | Clinician | Tier rules, facility fit thresholds and communication flags as one rules table the engineer codes from; severities for every finding type; the 4 test patient episodes (SYN-002 to SYN-005) written from the seeds, with Claude drafting and the clinician correcting; final check of every planted finding and "must not flag" item. Presents the patient story and the safety close |
| 2. Medication engine, findings format and evaluation | Eshan | List alignment rules, AI intent judgment with evidence, day 4 medication alert, `findings.json` format, eval harness that scores all 5 patients ("caught X of Y") |
| 3. Model on Modal, monitoring and facility engines | Engineer | Open-weight model served on Modal; one extraction call (facts with exact quotes) shared by all three vectors; tier, communication and facility fit rules coded from the clinician's table; pipeline that writes `findings.json` for any patient |
| 4. App, audio briefing and pitch | Product manager | Care manager app (timeline with three risk lanes, approve and dismiss, day 4 alert view, "Synthetic" labels), ElevenLabs SNF nurse briefing, pitch script, timekeeping, rehearsals and backup recording, README disclosure |

Why this split: the clinician is the only person who can make the rules and test cases credible, so they write rules and patients, not code. The engineer owns the model and the pipeline that everything depends on. The product manager owns what judges see and hear. Handoffs: clinician rules table to engineer by 8:00 PM Friday; engineer's extraction call to Eshan by 8:00 PM; `findings.json` from both engines to the app by 10:30 PM.

## Shared data contract

- `data/synthetic/patient_record.json`: patient profile, source documents with ids, 5 medication lists (each item cites its document), monitoring factors by stage, communication events.
- `facilities.json` (to build at kickoff): the 3 demo facilities (CCNs 335472, 335791, 335838) with CMS fields from `data/cms/snf_nyc_metro.csv`, synthetic capability fields from `data/synthetic/snf_capabilities_synthetic.csv`, and the metro and national benchmarks.
- `findings.json`: one format for all vectors. Fields: `id`, `vector` (medication, monitoring, facility), `subtype` (optional, e.g. communication), `type`, `concerns`, `stages`, `severity`, `explanation`, `evidence` (source id + exact quote), `missing_information`, `review_status`. See `data/synthetic/expected_findings.json`, which is both the answer key and the starter file for workstreams 1 and 4.

## Safety, privacy and evaluation

- Every finding quotes its source document or CMS dataset; no evidence, no finding.
- Rules first, AI second, so the model cannot invent medications or facts.
- Missing information is named, never guessed.
- The care manager approves or dismisses every finding and makes the placement decision. The platform never changes a medication or a placement.
- Patient-facing outputs only restate approved findings.
- Synthetic patients and synthetic facility capability data, labeled on every screen. Real public CMS facility data, shown by real name and cited to CMS.
- Evaluation: 5 patients with planted answers (demo patient plus SYN-002 to SYN-005, built from the Synthetic Hospital benchmark; see `data/synthetic/test_patient_seeds.json`). Report "caught X of Y" for discrepancies, intentional changes wrongly flagged, tier matches, communication gaps and facility fit.

## Timeline

1. Fri 5:00 to 6:40 PM (done): kickoff, roles confirmed, prep merged to main, Devin connecting to GitHub, ElevenLabs accounts ready. Building started about 1 hour 40 minutes behind plan, so Friday checkpoints move about an hour. Saturday does not move.
2. Fri 6:45 to 8:00 PM: clinician writes the rules table; engineer gets the model serving on Modal and the extraction call working; Devin builds the app's first version for the product manager, who writes the briefing script; Eshan builds the rules-only medication pass.
3. Fri 8:00 PM, handoffs: clinician's rules table to the engineer; engineer's extraction call to Eshan.
4. Fri 9:00 PM: go or no-go on Modal. If serving is not stable, switch the demo to a hosted model API and keep Modal in the pitch.
5. Fri 9:30 PM, checkpoint: one real finding per vector (atorvastatin omission, Tier 1 at discharge, Central Queens flagged); app shows three lanes from findings; audio briefing plays once.
6. Fri 10:30 PM: both engines feed the app.
7. Fri late evening, remote: all 8 planted findings found on the demo patient; clinician finishes the 4 test patient episodes.
8. Sat 8:00 to 10:00 AM: wire real engine output; eval scores. 9:00 AM: decide on caregiver page.
9. Sat 10:00 AM to 12:00 PM: polish, README disclosure, safety answers.
10. Sat 12:00 to 12:45 PM: 3 rehearsals and a recorded backup.
11. Sat 1:00 PM: submit. 1:15 PM: demo.

## Open decisions for kickoff

- ~~Accept the cuts?~~ **Decided: accepted.** Caregiver page is stretch; video, full search and home transition are pitch only. Add functionality if time allows.
- ~~Which NYC area?~~ **Decided: Astoria, Queens (ZIP 11105).** Planned: Central Queens Rehab & Nursing Center (CCN 335472; Maspeth; 3 stars; RN 0.36; discharge to community 30.9%, worse than national). Admitted to: Queens Boulevard Extended Care Facility (CCN 335791; Woodside; 4 stars; RN 0.75; 62.4%, better than national). Other fit: New York Center For Rehabilitation & Nursing (CCN 335838; Astoria; 5 stars; RN 1.30). Real names are shown, citing CMS.
- ~~Who checks tier rules and facility thresholds?~~ **Decided: the team's clinician.** Ask a mentor for a second look on Saturday morning if time allows.
- ~~Facility capability data?~~ **Decided: manufacture it, labeled "Synthetic, for demonstration".** `data/synthetic/snf_capabilities_synthetic.csv` covers all 439 facilities; the 3 demo facilities have fixed values. If a teammate's real source turns up and can be shown publicly, swap it in and cite it.
- ~~Model?~~ **Decided: open-weight model on Modal.** Each teammate has $200 in Modal credits. Fallback if serving is not stable by 9:00 PM Friday: a hosted model API for the demo, keeping the Modal path in the pitch.
- App framework?
- Owners: proposed by role above (clinician 1, Eshan 2, engineer 3, product manager 4). Confirm at kickoff.

## Judging criteria (from the event guide)

| Criterion | Weight |
| --- | --- |
| Impact and problem significance | 30% |
| AI innovation and technical excellence | 30% |
| Feasibility and implementation (working prototype, safety, privacy) | 25% |
| Presentation and demo | 15% |

Also eligible: Percepta Transformation Prize ($1,500) for fitting existing workflows and solving a real operational problem.
