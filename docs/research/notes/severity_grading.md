# Severity grading conventions for medication discrepancies and care-transition findings

Scope: evidence for a simple, deterministic severity scale (high / medium / low / info) for a hospital-to-SNF transitions risk engine. The scale is a team-set demo value for synthetic patients. It is not a validated clinical instrument. Items not verified against a fetched primary source are marked [uncertain].

## 1. NCC MERP Index for Categorizing Medication Errors (A–I) and adapting it for potential harm

### Takeaway
NCC MERP grades *actual outcome* of an error that already happened (A to I), grouped as no error / error-no harm / error-harm / error-death. A rules engine that flags *pre-harm* discrepancies sits at Category A ("capacity to cause error") or B to D. So NCC MERP is best used as vocabulary and as justification for a separate *potential-harm* scale, not as the scale itself.

### Cited Findings
- The index "classifies an error according to the severity of the outcome" and considers whether the error reached the patient and the degree of harm — [NCC MERP Index page](https://www.nccmerp.org/types-medication-errors). Official PDFs: [color 2022](https://www.nccmerp.org/sites/default/files/index-color-2021-draft-change-10-2022.pdf), [B&W 2022](https://www.nccmerp.org/sites/default/files/index-bw-2022.pdf), algorithm `algorColor2001-06-12.pdf` on the same site. (PDF text could not be extracted by my fetch tool; wording below comes from search excerpts quoting them.)
- Category D: "An error occurred that reached the patient and required monitoring to confirm that it resulted in no harm to the patient and/or required intervention to preclude harm" — [NCC MERP index PDF, via search excerpt](https://www.nccmerp.org/sites/default/files/index-bw-2022.pdf)
- Harm categories, as quoted in secondary sources reproducing the index — [IHS manual exhibit of NCC MERP index](https://IHS.gov/sites/ihm/themes/responsive2017/display_objects/documents/pc/p3c7/Manual_Exhibit_3-7-H_NCC_MERP_IndexforCatergorizingMedicationErrors.pdf); [PLoS One 2013 table](https://pmc.ncbi.nlm.nih.gov/articles/PMC3762818/table/pone-0070977-t005):
  - E: may have contributed to or resulted in temporary harm and required intervention
  - F: temporary harm requiring initial or prolonged hospitalization
  - G: may have contributed to or resulted in permanent harm
  - H: required intervention necessary to sustain life (e.g. CPR, defibrillation, intubation)
  - I: may have contributed to or resulted in death
- A–D are the no-harm categories; E–I are the harm categories. Harm defined in the NCC MERP glossary as "impairment of the physical, emotional, or psychological function or structure of the body and/or pain resulting therefrom" — [NCC MERP index PDF, via search excerpt](https://www.nccmerp.org/sites/default/files/index-bw-2022.pdf)
- [uncertain: from memory, not fetched verbatim] A = "Circumstances or events that have the capacity to cause error"; B = "An error occurred but the error did not reach the patient"; C = "An error occurred that reached the patient but did not cause patient harm."

### Inferences
- An engine finding on a discharge packet *before* the SNF administers anything is, in NCC MERP terms, Category A (capacity to cause error) or B (error not yet reached patient). Category D language ("monitoring to confirm no harm / intervention to preclude harm") is the natural framing for what the engine's tasks ask a clinician to do.
- Reconciliation research does not use NCC MERP for discrepancies; it uses a separate *potential ADE* severity scale (significant / serious / life-threatening; see §2). That is the better template for a potential-harm engine.

### Gaps
- No official NCC MERP adaptation for "potential" harm was found. Any mapping of engine levels to NCC MERP letters is the team's own convention.

## 2. Reconciliation studies that grade discrepancy severity

### Takeaway
Across studies, roughly a quarter to two-fifths of *unintentional* discrepancies are judged potentially harmful, and of those, roughly a quarter are serious or life-threatening. Omission is the dominant type. The standard Brigham/Schnipper severity ladder is **significant → serious → life-threatening**, adjudicated by physicians, which maps cleanly onto a 3-level scale.

### Cited Findings
- **Cornish 2005 (Arch Intern Med 165:424-9)**: 151 patients; 53.6% had ≥1 unintended discrepancy at admission; omission of a regularly used medication was the most common error (46.4%); 61.4% of discrepancies judged to have no potential for serious harm, **38.6% had potential to cause moderate to severe discomfort or clinical deterioration** — [PubMed 15738372](https://pubmed.ncbi.nlm.nih.gov/15738372/); [AHRQ PSNet summary](https://psnet.ahrq.gov/issue/unintended-medication-discrepancies-time-hospital-admission). Cornish used a 3-class potential-harm rating; [uncertain: exact class labels not fetched, commonly cited as Class 1 unlikely to cause discomfort/deterioration, Class 2 moderate discomfort or deterioration, Class 3 severe].
- **Tam 2005 systematic review (CMAJ 173:510-5)**: 22 studies; up to 67% of patients had ≥1 prescription-history error (60–67% omission or commission); 10–61% had ≥1 omission; in 6 studies (n=588) **11–59% of errors were clinically important**; authors caution that discrepancies are not necessarily errors — [CMAJ](https://www.cmaj.ca/content/173/5/510); [PSNet](https://psnet.ahrq.gov/issue/frequency-type-and-clinical-importance-medication-history-errors-admission-hospital)
- **Pippins 2008 (J Gen Intern Med 23:1414-22)**, 180 patients: 2,066 discrepancies, 939 (45%) unintentional; **257 (27% of unintentional) potential ADEs, 1.4/patient**; 75% of PADEs arose at discharge; 72% due to history-taking errors — [PMC2518028](https://pmc.ncbi.nlm.nih.gov/articles/PMC2518028)
  - Types of unintentional discrepancies: omission 60%, dose 21%, frequency 10%, additional medication 5%, substitution 4% — [PMC2518028](https://pmc.ncbi.nlm.nih.gov/articles/PMC2518028)
  - Severity scale (Appendix 2): **Significant** = little or no threat to life/function; **Serious** = can cause persistent alteration of daily function; errors causing over-anticoagulation or hypotension counted as serious; **Life-threatening** = would put patient at risk of death if untreated (example: omitted amiodarone at discharge used to prevent VT). Likelihood of harm rated on a 6-point confidence scale; κ=0.95 for potential for harm — [PMC2518028](https://pmc.ncbi.nlm.nih.gov/articles/PMC2518028)
  - 59/257 PADEs (23%) were serious. Classes: cardiovascular 20% of PADEs; per-prescription PADE rates high for gout meds (54%), muscle relaxants (38%), lipid-lowering (20%) — small samples — [PMC2518028](https://pmc.ncbi.nlm.nih.gov/articles/PMC2518028)
- **PILL-CVD (Kripalani 2012, Ann Intern Med 157:1-10)**, 851 cardiac patients, 30 days post-discharge: potential ADE defined as a discrepancy/non-adherence with **>50% likelihood of harm without correction**; 50.8% of patients had ≥1 clinically important error; of 777 errors, **significant 75.2%, serious 22.9%, life-threatening 1.8%**, none fatal; potential ADEs dominated by cardiovascular agents (42.7%), diuretics (12.3%), lipid-lowering (8.3%), hypoglycemics (8.3%) — [PMC3575734](https://pmc.ncbi.nlm.nih.gov/articles/PMC3575734)
- **MARQUIS1**: baseline mean 3.35 unintentional discrepancies/patient (site range 2.35–4.67); potentially harmful discrepancies **0.45/patient** (range 0.13–0.82); the intervention reduced total but not potentially harmful discrepancies — [MARQUIS design, PMC3698100](https://pmc.ncbi.nlm.nih.gov/articles/PMC3698100/); [AHRQ Schnipper report](https://www.ahrq.gov/sites/default/files/2024-02/schnipper2-report.pdf)
- **MARQUIS2**: unintentional discrepancies fell from 2.85 to 0.98/patient (IRR 0.95/month); **harm was not adjudicated**; authors estimate ~25% of discrepancies have potential for harm based on prior work — [PMC10964422](https://pmc.ncbi.nlm.nih.gov/articles/PMC10964422)
- **Tjia 2009 (J Gen Intern Med 24:630-5), hospital-to-SNF**: discrepancies in 71.4% of SNF admissions, 21.3% of admission medications, mean 3.5/admission; discharge summary vs referral form disagreed in 52.3% of admissions and accounted for 62% of discrepancies; types: dose 42.4%, route 42.0%, frequency 30.5%, drug name 29.3%; classes: GI 15.6%, cardiovascular 12.7%, **opioids 12.3%**, neuropsychiatric 7.9%, **hypoglycemics 7.7%**, **anticoagulants 6.9%**, antibiotics 6.7%; **harm not measured** — [PMC2669872](https://pmc.ncbi.nlm.nih.gov/articles/PMC2669872)

### Inferences
- A demo base-rate claim that is defensible: "about a quarter of unintentional discrepancies carry potential for harm (Pippins 27%; MARQUIS2 estimate ~25%; Cornish 38.6% moderate-severe), and roughly a quarter of those are serious or life-threatening (Pippins 23% serious; PILL-CVD 24.7%)."
- Tjia's finding that most SNF discrepancies arise between two hospital documents (discharge summary vs referral form) directly supports a deterministic "conflicting source documents" finding type.
- Pippins explicitly ranks over-anticoagulation and hypotension as "serious," and an antiarrhythmic omission as "life-threatening," which gives drug-class anchors for the HIGH tier.

### Gaps
- No study found that tabulates potential-harm severity *by discrepancy type* (omission vs duplication vs dose vs lost stop date). Type-level severity in the engine is therefore a team convention.
- "Lost duration / stop date" (e.g. antibiotic course end, anticoagulant bridging) was not a distinct category in these studies; [uncertain] it is often folded into "frequency/duration" or "omission of instruction."

## 3. Drug classes that push severity up

### Takeaway
Two federal/standards sources converge on the same short list: anticoagulants/antithrombotics, insulin and oral hypoglycemics, and opioids. These justify an automatic severity upgrade when a finding involves them.

### Cited Findings
- HHS **National Action Plan for ADE Prevention (2014)** targets three classes: **anticoagulants, diabetes agents (insulin and oral hypoglycemics), and opioids**, chosen for common use and "very high potential to cause clinically significant, preventable, and measurable adverse events" — [ADE Action Plan PDF](https://health.gov/sites/default/files/2019-09/ADE-Action-Plan-508c.pdf); [PubMed 26215524](https://pubmed.ncbi.nlm.nih.gov/26215524); [ODPHP blog](https://odphp.health.gov/news-archive/blog/2015/08/improving-patient-safety-through-the-national-action-plan-for-adverse-drug-event-prevention/index.html)
- HHS stated about 2 in 3 hospital ADEs involve opioids, anticoagulants or diabetes agents — [ODPHP 2016 blog](https://odphp.health.gov/news-archive/blog/2016/10/proposed-targets-announced-to-reduce-adverse-drug-events/index.html)
- **ISMP high-alert medications**: drugs with heightened risk of significant harm when used in error. ISMP publishes separate lists for acute care, community/ambulatory, and **long-term care (2021)** — [PSNet LTC list](https://psnet.ahrq.gov/issue/ismp-list-high-alert-medications-long-term-care-ltc-settings); [ECRI/ISMP LTC page](https://home.ecri.org/blogs/ismp-resources/high-alert-medications-in-long-term-care-ltc-settings); [LTC 2021 PDF mirror](https://scchc.org/wp-content/uploads/2023/01/HighAlertMedications_LTC-2021.pdf). ISMP Canada's LTC adaptation lists anticoagulants, chemotherapy, hypoglycemics, insulins, parenteral nutrition, and opioids — [ISMP Canada LTC](https://www.ismp-canada.org/LTC/high-alert-medications.htm)
- [uncertain: ismp.org returned 403; from memory] ISMP acute-care list includes antithrombotic agents (anticoagulants, factor Xa inhibitors, direct thrombin inhibitors, glycoprotein IIb/IIIa inhibitors), insulin (SC and IV), sulfonylurea hypoglycemics (oral), opioids (all routes), and IV adrenergic antagonists (e.g. propranolol, metoprolol). Oral beta blockers are not on the acute list. — [ISMP acute list](https://www.ismp.org/recommendations/high-alert-medications-acute-list); [2018 acute PDF mirror](https://ajemjournal.com/sites/default/files/attachments/2018-08/highAlert2018-Acute-Final.pdf)
- Pippins counts potential over-anticoagulation and hypotension as "serious" — [PMC2518028](https://pmc.ncbi.nlm.nih.gov/articles/PMC2518028)
- Tjia cites prior work linking changes to warfarin, insulin and codeine to adverse events — [PMC2669872](https://pmc.ncbi.nlm.nih.gov/articles/PMC2669872)

### Inferences
- Engine rule: any discrepancy (omission, duplication, dose, lost stop date) involving an anticoagulant/antithrombotic, insulin/sulfonylurea, or opioid → HIGH. Citation: HHS ADE Action Plan + ISMP high-alert.
- NSAID + anticoagulant/antiplatelet co-listing (bleeding) and duplicated beta blockers (bradycardia/hypotension) are pharmacologically well recognized interactions/duplications; I did not fetch a primary source for them in this pass. [uncertain] Recommend citing Beers Criteria (AGS 2023) for NSAID avoidance with anticoagulants in older adults if another researcher covers it. Duplicated beta blocker → hypotension aligns with Pippins' "hypotension = serious."

### Gaps
- Exact current ISMP list wording could not be fetched (403). Verify on ismp.org before quoting in product copy.

## 4. Intentional, documented changes (holds, substitutions)

### Takeaway
Every study separates **intentional documented** changes (not discrepancies), **intentional undocumented** changes (counted as documentation discrepancies / latent errors), and **unintentional** changes (true discrepancies). A held medication with a documented reason and resume criterion is not a discrepancy, so the engine should surface it as an INFO/monitoring task, not a risk.

### Cited Findings
- Pippins: physician teams classified each discrepancy; intentional-but-undocumented discrepancies were recorded as "not clearly intentional" and treated as potential latent errors — [PMC2518028](https://pmc.ncbi.nlm.nih.gov/articles/PMC2518028)
- Cornish: medical team classified discrepancies as intentional or unintentional; only unintended discrepancies were rated for harm — [PubMed 15738372](https://pubmed.ncbi.nlm.nih.gov/15738372/)
- MARQUIS2: pharmacist reviewed the record for a clinical explanation; unresolved cases went to the medical team to distinguish intentional from unintentional — [PMC10964422](https://pmc.ncbi.nlm.nih.gov/articles/PMC10964422)
- Tjia excluded differences from the home list/prior MAR alone because they "may have been intentional omissions based on the patient's hospital course"; of reconciled SNF discrepancies, 67.3% continued, 21.0% modified, 11.7% discontinued; 86.7% reconciled within 24h — [PMC2669872](https://pmc.ncbi.nlm.nih.gov/articles/PMC2669872)
- NCC MERP Category D framing ("required monitoring to confirm no harm and/or intervention to preclude harm") — [NCC MERP](https://www.nccmerp.org/sites/default/files/index-bw-2022.pdf)

### Inferences
- Deterministic decision tree for a medication that differs between pre-admission list and discharge list:
  1. Documented reason present (hold/stop/substitution) → **not a discrepancy**. If a resume criterion exists (e.g. "resume apixaban when Hgb stable", "restart lisinopril when SBP >110"), emit an **INFO monitoring task**: drug, criterion, who reviews, by when. Upgrade the task's priority (not its severity) if the drug is high-alert.
  2. Change present but no documented reason → **"undocumented change"** (Pippins' latent error) → MEDIUM, or HIGH if high-alert drug.
  3. Held with no resume criterion and no stop decision → "open-ended hold," at least MEDIUM; HIGH for anticoagulants/insulin/antiarrhythmics (Pippins' amiodarone omission example).
- A held drug with a resume criterion converts to a task object: `{drug, hold_reason, resume_criterion, data_needed (e.g. lab), owner_role, due}`. The engine checks only that each field exists; whether the criterion is met is a clinician decision.

### Gaps
- No study found that specifies how holds with resume criteria should be tracked after transfer; this is design, not evidence.

## 5. Severity for non-medication transition findings

### Takeaway
Harm scales for general patient-safety events exist (AHRQ Common Formats Harm Scale, WHO), but they too grade actual harm. For communication failures, the Joint Commission's Sentinel Event Alert 58 is the most citable anchor that hand-off gaps cause serious harm, including in hospital-to-long-term-care transfers.

### Cited Findings
- **AHRQ Common Formats Harm Scale v1.2 (2012)**: 5-point severity (death, severe, moderate, mild, no harm, plus "unknown") with a 2-point duration axis; modest interrater reliability reported — [PSNet reliability study](https://psnet.ahrq.gov/issue/reliability-ahrq-common-format-harm-scales-rating-patient-safety-events); [PubMed 31984316](https://pubmed.ncbi.nlm.nih.gov/31984316/). [uncertain] exact category definitions not fetched; see pso.ahrq.gov.
- WHO uses a similar five-level harm scale (none, mild, moderate, severe, death) — [PMC5352561 (via search snippet)](https://pmc.ncbi.nlm.nih.gov/articles/PMC5352561) [uncertain: snippet-level]
- **Joint Commission Sentinel Event Alert 58 (Sept 2017), "Inadequate hand-off communication"**: covers transfers within hospitals and to long-term care; links inadequate hand-offs to delays in treatment, falls, medication errors, wrong-site surgery; contributing factors include insufficient or misleading information and lack of a standardized hand-off; recommends standardized tools (e.g. I-PASS) and EHR support — [Joint Commission SEA 58 PDF](https://digitalassets.jointcommission.org/api/public/content/a05e74ef89484e2084b6511189b73a99); [PSNet](https://psnet.ahrq.gov/issue/inadequate-hand-communication)
- Tjia: 52.3% of SNF admissions had conflicting discharge summary vs referral form — [PMC2669872](https://pmc.ncbi.nlm.nih.gov/articles/PMC2669872)

### Inferences
- Suggested mapping (team convention): missing/contradictory critical hand-off content that affects a high-alert drug or pending result → HIGH; missing caregiver/goals-of-care/follow-up plan → MEDIUM; facility capability mismatch (e.g. receiving SNF lacks IV/dialysis/wound service the plan requires) → HIGH if the plan depends on it on day 1, else MEDIUM; formatting/non-critical omissions → LOW.

### Gaps
- No validated severity scale for "missing caregiver plan" or "facility mismatch" was found. AHRQ MATCH toolkit was not fetched in this pass.

## 6. Proposed demo scale and review-supporting phrasing

### Takeaway
Use a 4-level scale whose labels describe **review priority**, not harm that will happen. Anchor HIGH to the high-alert classes and to Pippins' "serious/life-threatening" examples, MEDIUM to other unintentional or undocumented discrepancies, LOW to minor/non-critical gaps, INFO to documented intentional changes and monitoring tasks.

### Cited Findings
- Severity labels in the literature are "potential" and adjudicated by clinicians (Pippins, PILL-CVD), with likelihood and severity rated separately — [PMC2518028](https://pmc.ncbi.nlm.nih.gov/articles/PMC2518028); [PMC3575734](https://pmc.ncbi.nlm.nih.gov/articles/PMC3575734)
- Tam notes discrepancies are not necessarily errors — [CMAJ](https://www.cmaj.ca/content/173/5/510)

### Inferences
Proposed table (TEAM-SET DEMO VALUES, not validated):

| Level | Rule examples (deterministic by finding type) | Literature anchor |
|---|---|---|
| HIGH, review before first dose | Any omission/duplication/dose change/lost stop date for anticoagulant, antiplatelet+anticoagulant, insulin/sulfonylurea, opioid; NSAID co-listed with anticoagulant; duplicated beta blocker or other duplicate antihypertensive class; open-ended hold of anticoagulant/insulin/antiarrhythmic | HHS ADE Plan; ISMP; Pippins "serious" (over-anticoagulation, hypotension) and "life-threatening" (antiarrhythmic omission) |
| MEDIUM, review within 24h | Unintentional omission/dose/frequency discrepancy for other chronic meds; undocumented change; discharge summary vs referral form conflict; missing caregiver or follow-up plan | Pippins/Cornish typical PADE; Tjia document conflicts; SEA 58 |
| LOW, review at routine reconciliation | Route/formulation differences without dose change; PRN differences for non-high-alert drugs; minor documentation gaps | Tjia (route 42% of SNF discrepancies) [severity is team judgment] |
| INFO, monitoring task | Documented intentional hold/stop/substitution; hold with resume criterion → task | Pippins/Cornish/MARQUIS intentional exclusion; NCC MERP D "monitoring" |

Phrasing guidance (supports review, not conclusions):
- Say "Potential for harm: high, review before first SNF dose," not "Patient will bleed."
- Name the evidence and source documents: "Apixaban appears on the pre-admission list but not on the discharge medication list. No hold reason found in the discharge summary."
- State what a clinician should confirm, not what to do: "Confirm whether this omission is intentional."
- Avoid "error" until a clinician confirms; use "discrepancy" or "unexplained difference" (Tam).
- Label the scale in-product: "Priority levels are a demo rule set, not a validated clinical score."

### Gaps
- No published deterministic (rule-based, non-adjudicated) severity mapping by finding type was found; all published grading relies on clinician adjudication with modest-to-high reliability. The engine's mapping is a heuristic proxy.
