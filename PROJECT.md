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
    - Facility: Central Queens Rehab & Nursing Center (Maspeth) has 3 stars, so ratings alone look fine, but its adjusted RN hours are in the bottom quarter (0.36 per resident day) and it sends 30.9% of patients home, which CMS rates worse than national. Two good fits are shown: Queens Boulevard Extended Care Facility (Woodside, 1.7 miles; 0.75 RN hours; 62.4% home, better than national) and New York Center For Rehabilitation & Nursing (Astoria, 0.6 miles; 5 stars; 1.30 RN hours). The engine names what public data cannot answer: language access for the Spanish-speaking daughter and bed availability, to confirm by phone. The care manager approves and picks Queens Boulevard. All facility values cite CMS and the measurement period.
3. **1:05 to 1:35, handoff.** 20 seconds of the SNF nurse audio briefing.
4. **1:35 to 2:25, SNF day 4.** Bleeding-risk alert (ibuprofen on top of enoxaparin); re-score to Tier 2 with the caregiver question named as missing; communication gap (daughter not told of any day 4 change), which blocks the move home; lisinopril task overdue.
5. **2:25 to 3:00, how it works and why it is safe.** Architecture, eval scores, human approval, synthetic patients, public facility data. Close on the vision.

## Three risk vectors

All three follow one pattern: **AI extracts facts from documents with citations, plain rules make the call, AI explains it and names what is missing.** Every threshold is a team-set demo value, labeled in the app, and checked by a clinician mentor.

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
| Language and capabilities | Staff languages, dialysis, IV therapy, wound care, bed available | **Not in public data.** Shown as "confirm with facility" and listed as missing information; never invented for a real, named facility |

Not in public data: staff languages, specialty capabilities, insurance accepted, bed availability. Pitch line: ratings are public; capabilities, language and beds come from facility intake systems, the next integration.

## Workstreams

| Workstream | Owner | Delivers |
| --- | --- | --- |
| 1. Data and audio | TBD | Patient record, CMS facility data (done), RxNorm drug matching, 6 more test patients, then the ElevenLabs audio briefing |
| 2. Medication engine and findings format | Eshan | List alignment rules, AI intent judgment with evidence, day 4 medication alert, findings format, eval scoring |
| 3. Monitoring tier and facility fit | TBD | Factor extraction, tier rules, communication gap checks, facility fit rules, day 4 re-score |
| 4. Care manager app and pitch | TBD | Timeline with three risk lanes, approve buttons, alert view, pitch and backup recording |

## Shared data contract

- `data/synthetic/patient_record.json`: patient profile, source documents with ids, 5 medication lists (each item cites its document), monitoring factors by stage, communication events.
- `facilities.json` (to build at kickoff): the 3 demo facilities (CCNs 335472, 335791, 335838) with CMS fields from `data/cms/snf_nyc_metro.csv`, the unknown capability fields from `data/synthetic/facility_profiles_synthetic.json`, and the metro and national benchmarks.
- `findings.json`: one format for all vectors. Fields: `id`, `vector` (medication, monitoring, facility), `subtype` (optional, e.g. communication), `type`, `concerns`, `stages`, `severity`, `explanation`, `evidence` (source id + exact quote), `missing_information`, `review_status`. See `data/synthetic/expected_findings.json`, which is both the answer key and the starter file for workstreams 1 and 4.

## Safety, privacy and evaluation

- Every finding quotes its source document or CMS dataset; no evidence, no finding.
- Rules first, AI second, so the model cannot invent medications or facts.
- Missing information is named, never guessed.
- The care manager approves or dismisses every finding and makes the placement decision. The platform never changes a medication or a placement.
- Patient-facing outputs only restate approved findings.
- Synthetic patients, labeled on every screen. Real public CMS facility data, shown by real name and cited to CMS.
- Evaluation: 7 patients with planted answers (demo patient plus 6). Report "caught X of Y" for discrepancies, intentional changes wrongly flagged, tier matches, and communication gaps.

## Timeline

1. Fri 5:00 to 5:30 PM: agree the JSON files, roles, demo area; pick Facilities A, B, C.
2. Fri 5:30 to 8:00 PM: one real finding per vector; app shows three lanes; audio plays once.
3. Fri evening: all 8 planted findings found; 6 test patients written.
4. Sat 8:00 to 10:00 AM: wire real engine output; eval scores. 9:00 AM: decide on caregiver page.
5. Sat 10:00 AM to 12:00 PM: polish, README disclosure, safety answers.
6. Sat 12:00 to 12:45 PM: 3 rehearsals and a recorded backup.
7. Sat 1:00 PM: submit. 1:15 PM: demo.

## Open decisions for kickoff

- ~~Accept the cuts?~~ **Decided: accepted.** Caregiver page is stretch; video, full search and home transition are pitch only. Add functionality if time allows.
- ~~Which NYC area?~~ **Decided: Astoria, Queens (ZIP 11105).** Planned: Central Queens Rehab & Nursing Center (CCN 335472; Maspeth; 3 stars; RN 0.36; discharge to community 30.9%, worse than national). Admitted to: Queens Boulevard Extended Care Facility (CCN 335791; Woodside; 4 stars; RN 0.75; 62.4%, better than national). Other fit: New York Center For Rehabilitation & Nursing (CCN 335838; Astoria; 5 stars; RN 1.30). Real names are shown, citing CMS.
- Who checks tier rules and facility thresholds (clinician on team or mentor)?
- **Open: facility capability data (language, dialysis, IV therapy, wound care, beds).** A teammate may have this for SNFs and is checking. Until then the fields stay unknown and show as "confirm with facility". If it comes in: confirm its source and that we can use it in a public demo, and cite it on screen like CMS. With it, Spanish language access could become part of why the care manager picks Queens Boulevard.
- Model: **leaning open-weight model on Modal** (privacy story); a teammate is evaluating. Not final.
- App framework?
- Owners for workstreams 1, 3, 4.

## Judging criteria (from the event guide)

| Criterion | Weight |
| --- | --- |
| Impact and problem significance | 30% |
| AI innovation and technical excellence | 30% |
| Feasibility and implementation (working prototype, safety, privacy) | 25% |
| Presentation and demo | 15% |

Also eligible: Percepta Transformation Prize ($1,500) for fitting existing workflows and solving a real operational problem.
