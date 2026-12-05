# Clinical rules table

Approved by the team clinician, Fri Dec 4, 2026. This is the table the engines code from. `engine/rules.json` holds the values and tags each coded rule with the id used here; rules not yet coded are under `pending_implementation` in that file and ordered in `docs/implementation_plan.md`.

**Every threshold here is a team-set demo value, not a clinical standard, and the app labels it that way.** Evidence behind each rule: `docs/research/SNF transition rules evidence.md` (notes in `docs/research/notes/`).

Basis key: **Reg** = regulation, **Evid** = published evidence, **Team** = team-set demo value. Status: **Coded** = in the engine now; **Partial** = coded in a simpler form; **Pending** = accepted, not coded.

## 1. Monitoring tier

Evaluated at every stage. The highest triggered tier wins. A factor never documented is named as missing, never assumed.

| Id | Condition | Output | Basis | Status |
|---|---|---|---|---|
| T1-a | Transfers need moderate assist of 1 or more (including assist of 2), or unable to walk | Tier 1 | Team; skilled-need definition is Reg (42 CFR 409.33, 409.34) | Partial: assist of 2 and unable to walk coded (`mobility_dependent`); moderate assist pending |
| T1-b | Delirium positive in the last 48 hours (4AT 4 or more, or CAM positive) | Tier 1 | Evid (4AT 4 or more predicts poor outcome after hip fracture) | Partial: impaired cognition with no caregiver is Tier 1 |
| T1-c | Systolic BP below 90, vasopressor in the last 24 hours, systolic BP 180 or higher, new continuous oxygen, or SpO2 below 88% at rest or 85% or less on exertion | Tier 1 | Reg (observation of a changing condition is skilled care) + Team cutoffs | Partial: extraction labels vitals "unstable"; numeric cutoffs pending |
| T1-d | Complex wound: aseptic dressing with prescription treatment, stage 3 or 4 pressure injury, or wound vac | Tier 1 | Reg (409.33) | Pending (wound needing care is Tier 2 now) |
| T2-a | Walks with a device and standby, contact-guard or minimal assist, or stairs need contact guard | Tier 2 | Team | Coded (`mobility_needs_help`) |
| T2-b | Any active high-alert medication: anticoagulant, insulin or sulfonylurea, opioid | Tier 2 at minimum | Evid (HHS ADE Action Plan priority classes) | Coded (`high_risk_meds`) |
| T2-c | Delirium during this admission, now resolved, or cognition impaired | Tier 2 at minimum | Evid factor, Team floor | Coded (`cognition_impaired`) |
| T2 other | Wound needing nursing care; abnormal vitals; high readmission risk (HOSPITAL score 7 or more) | Tier 2 | Evid / Team | Coded |
| T3 | None of the above and stable vitals documented | Tier 3 | Team | Coded |
| G-1 | Tier 2 at home only with a caregiver documented as available to supervise. Unknown: name it as missing and do not step down. Documented as not available: stay in the Tier 1 setting. | Gate | Evid (no partner predicts not returning home) | Partial: unknown is named missing; "not available" keeps Tier 1 only for assisted mobility |
| G-2 | Any open communication flag at medium or higher blocks a move from Tier 1 to Tier 2 | Gate | Team | Coded |

A high-alert medication alone never forces Tier 1; nearly every hip fracture patient leaves on an anticoagulant.

## 2. Communication flags, by user

Three users: **Discharging facility** (hospital), **Receiving facility** (SNF), **Patient and caregiver**.

| Id | Owner to recipient | Condition | Severity | Basis | Status |
|---|---|---|---|---|---|
| C-1 | Discharging to receiving | Discharge summary is missing any of: medication list with reasons for changes; resume criteria for held medications; anticoagulant stop date; caregiver contact; pending tasks (for example staple removal) | Medium | Reg (42 CFR 482.43(b), "all necessary medical information") + Team field list | Pending |
| C-2 | Discharging to caregiver | No caregiver name, relationship and phone recorded, or caregiver not notified of the transfer | Medium | Reg (NY CARE Act, PHL 2994-jj, 2994-kk) | Partial: "no caregiver contact on file" |
| C-3 | Either facility to patient and caregiver | New high-alert medication or new interaction risk with no documented teach-back | Medium | Evid (AHRQ Health Literacy Toolkit, Project RED) | Coded |
| C-4 | Receiving to patient and caregiver | Significant change with no update to patient or representative within 24 hours. Triggers: new high-alert or interacting order; systolic BP 150 or higher on two readings, or below 90; a fall; a tier change; a change in discharge plan. High if a fall with injury. | Medium | Reg (42 CFR 483.10(g)(14), "immediately"); 24 hours is Team | Coded for extracted changes and new medications; numeric BP trigger pending |
| C-5 | Receiving to caregiver | No caregiver contact for more than 72 hours during the SNF stay | Low | Team | Pending (last update date is shown in the C-4 explanation) |
| C-6 | Any to caregiver | Caregiver prefers a language other than English and no qualified interpreter use is documented. Family members or untrained bilingual staff do not count. | Medium | Reg (ACA Section 1557, 2024 rule) | Pending (language is named as missing information) |
| C-7 | Receiving to discharging facility or PCP | Tier change or new high-severity finding with no SBAR note back | Low | Evid (INTERACT); no rule requires it | Pending |

## 3. Facility fit (for a Tier 1 patient)

| Id | Condition | Output | Basis | Status |
|---|---|---|---|---|
| FAC-1 | `special_focus_status` = SFF | Exclude from default ranking; care manager can override with a documented reason (patient choice, 42 CFR 482.43) | Reg | Coded; override recorded locally in the standalone review for named facilities |
| FAC-2 | SFF Candidate, or `abuse_icon` = Y, or overall rating 1 | High; care manager must acknowledge | Reg / Team | Coded (hard flag) |
| FAC-3 | `qrp_ppr_vs_national` = Worse | High on its own | Evid (claims-based) | Coded |
| FAC-4 | `adjusted_rn_staffing_hours_per_resident_per_day` below 0.49 (NYC metro 25th percentile) | Fit flag | Evid (direction) + Team (cutoff) | Coded |
| FAC-5 | `qrp_dtc_vs_national` = Worse | Fit flag | Evid | Coded |
| FAC-6 | Infections requiring hospitalization (HAI): rate and comparison to the national rate | Info only; does not affect findings or ranking | Evid | Coded |
| FAC-7 | A needed capability is N (wound program, respiratory therapy, dialysis, IV therapy) | High | Team (synthetic capability data) | Coded |
| FAC-8 | A caregiver's language is not in `staff_languages` and interpreter access is not in-person staff | Fit flag | Evid, indirect (synthetic capability data) | Coded |
| Roll-up | 1 ordinary fit flag = medium; 2 or more = high | | Team | Coded |

Blank capability values are unknown, not explicit `N`. CCNs absent from the CMS dataset are unscored and not ranked.

Context only, never flagged: star ratings, turnover, fines, falls, pressure ulcers. Never write "below the federal minimum": those figures use reported hours, not adjusted hours, and the 2024 minimums were repealed.

## 4. Severity

| Level | Assigned when |
|---|---|
| High: review before the next dose | Any discrepancy involving an anticoagulant, insulin or sulfonylurea, or opioid; NSAID with an anticoagulant; duplicated beta blocker; FAC-1, FAC-2, FAC-3, FAC-7; facility roll-up of 2 or more |
| Medium: review within 24 hours | Other unexplained medication differences; C-1, C-2, C-3, C-4, C-6; one ordinary facility fit flag |
| Low | Route or formulation differences only; C-5, C-7 |
| Info | Tier assignments; documented intentional holds and switches. A hold with a resume criterion becomes a task, overdue when its criterion is met. |

Wording: "potential for harm" or "unexplained difference", never "error", until a clinician confirms. A documented diagnosis can raise severity one level (`med_engine/tables.py` `RISK_CONTEXT`). Diuretics are also treated as high-alert for omissions (heart failure readmission risk; Eshan's addition, kept).

## Decisions recorded Dec 4, 2026

1. F3 (enoxaparin stop date lost) is **high**, not medium. Duration findings for high-alert classes now raise to high, and opioids are a high-alert class in the medication engine.
2. The 24-hour window stands in for "immediately" in 42 CFR 483.10(g)(14); CMS's F580 guidance was not confirmed to say 24 hours.
3. A Special Focus Facility is excluded from default ranking with a documented override, not hidden.
4. T1-c vital sign cutoffs and the C-5 72-hour window are accepted as demo values.

5. Reconciling PR #7 (Dec 4, 2026): T1-c adds a respiratory trigger (SYN-003 new oxygen, exertional SpO2 85%); T1-a covers moderate assist of 1 or more (SYN-004 at discharge). SYN-004 day 4 (minimal assist) is Tier 2, blocked by its communication gap.
6. No "critical" level: the scale stays at 4 levels, and enoxaparin given with documented heparin-induced thrombocytopenia (SYN-004) is High.
7. Two different anticoagulants at once are labeled "interaction", not "duplication".
8. The tiers have no "return to hospital" outcome. This is a stated demo limit (SYN-002 worsens on day 4 and stays Tier 1).

## Not verified (check before citing as law on stage)

- The "at the time of discharge" wording in 482.43(b).
- Whether the NY CARE Act 24-hour instruction rule (2994-ll) reaches SNF transfers.
- Whether the December 2025 staffing repeal was finalized in 2026.
- Current ISMP high-alert list wording.
