# Facility-fit flags: evidence linking CMS Care Compare fields to outcomes for short-stay, high-acuity SNF patients

Research date: 2026-12-04. Scope: US SNFs, CMS Provider Data Catalog (PDC) fields, applied to 439 NYC metro SNFs. Some items were not fully verified because time was limited and primary CMS PDFs would not parse. These are marked [uncertain]. All thresholds proposed here are **demo thresholds**, not clinically validated cut points.

Local distribution (supplied by caller, not re-verified): adjusted RN HPRD Q1 0.49 / median 0.65 / Q3 0.88; Discharge to Community (DTC) worse than national 91/439; Potentially Preventable Readmissions (PPR) worse 7/439; HAI worse 26; abuse icon 20; Special Focus Facility (SFF) 1, plus 4 candidates.

## RN staffing and outcomes; regulatory thresholds; comparator and cutoff

### Takeaway
Higher RN staffing is consistently associated with better nursing home outcomes: fewer pressure ulcers, infections, rehospitalizations, ED visits, and deaths. The evidence is mostly observational and mostly from long-stay residents. The 0.75 RN HPRD figure from the CMS 2001 study is the best-known evidence-based floor. The 2024 federal minimums (0.55 RN, 3.48 total) were repealed in December 2025 and are now only reference points. For a high-acuity patient, a bottom-quartile adjusted-RN flag (below about 0.49 locally) is a defensible soft "review" signal. It is not a hard stop.

### Cited Findings
- Harrington, Dellefield, Halifax, Fleming, Bakerjian, "Appropriate Nurse Staffing Levels for U.S. Nursing Homes," *Health Services Insights* 2020;13. This literature review finds that higher RN staffing is associated with fewer pressure ulcers, fewer infections, less antipsychotic overuse, and lower mortality. It reports that higher nurse staffing is strongly related to fewer ER visits and rehospitalizations, and that the strongest associations are with fewer survey deficiencies. The review gives no pooled effect sizes. — [PMC7328494](https://pmc.ncbi.nlm.nih.gov/articles/PMC7328494)
- The same paper restates the CMS 2001 staffing study minimum of 0.75 RN HPRD and 4.1 total HPRD, with CNAs at 2.8 to 3.0, as the level needed to prevent harm. Its acuity-based benchmarks are much higher for complex patients: about 1.85 RN HPRD for "extensive services," 1.36 for "special care," and 1.03 for "clinically complex." In 2019 the national average was 3.89 total and 0.68 RN HPRD. — [PMC7328494](https://pmc.ncbi.nlm.nih.gov/articles/PMC7328494)
- Harrington's 2007 Senate testimony describes the CMS/Abt 2001 study as finding that a minimum of 4.1 HPRD was needed to prevent harm, with 0.75 RN, 0.55 LPN/LVN, and 2.8 NA. The study's threshold analysis was conducted for long-stay residents. — [Senate Aging testimony](https://www.aging.senate.gov/download/charlene-harrington-testimony-050207?download=1)
- Critics of the 2001 thresholds note that the study only modeled whether staffing reduced the probability of falling below low-performance thresholds. It ignored effects in higher-performing homes. — [GAO-03-176 / critique](https://www.gao.gov/assets/gao-03-176.pdf) [uncertain: attribution of this critique to the GAO report versus another source in the search results was not confirmed]
- Short-stay evidence (Ganz et al., older): higher RN, total licensed, and nurse aide staffing was associated with lower hospital-transfer rates for selected diagnoses among short-stay SNF patients. The authors concluded that recommended staffing levels could not be justified by reduced transfers alone, except in facilities with high baseline transfer rates. — [PMC1145183](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC1145183/); [PubMed 16264305](https://pubmed.ncbi.nlm.nih.gov/16264305/)
- A daily PBJ analysis of all certified nursing homes found that higher staffing on the prior day was associated with fewer hospitalizations, while same-day staffing correlated positively, likely from reverse causation. RN, LPN, and CNA hours were analyzed separately. — [PMC9955393](https://pmc.ncbi.nlm.nih.gov/articles/PMC9955393)
- Long-stay residents: more RN direct-care time was strongly associated with better outcomes. More CNA and LPN time was associated with fewer pressure ulcers only. — [PMC3695646](https://pmc.ncbi.nlm.nih.gov/articles/PMC3695646)
- 2024 final rule (89 FR, published 2024-05-10) set 3.48 total HPRD, 0.55 RN HPRD, 2.45 NA HPRD, and a 24/7 onsite RN requirement. — [Federal Register 2024-08273](https://www.federalregister.gov/documents/2024/05/10/2024-08273/medicare-and-medicaid-programs-minimum-staffing-standards-for-long-term-care-facilities-and-medicaid); [HHS press release](https://www.hhs.gov/press-room/hhs-cleanup-federal-nursing-home-minimum-staffing-standards-rule-expands-access-rural-tribal-health-care.html)
- Status of the 2024 rule:
  - A Texas federal court blocked the rule in April 2025.
  - Section 71111 of Pub. L. 119-21 (the 2025 reconciliation law) bars CMS from implementing or enforcing the staffing minimums through September 30, 2034.
  - CMS published an interim final rule on 2025-12-03 (90 FR 55687) that repeals the minimum HPRD and 24/7 RN provisions. The facility assessment and Medicaid payment transparency provisions remain. Comments were due 2026-02-02.
  - The pre-2024 requirement of an RN for 8 consecutive hours a day, 7 days a week, remains in place.
  - Sources: [Federal Register 2025-21792](https://www.federalregister.gov/documents/2025/12/03/2025-21792/medicare-and-medicaid-programs-repeal-of-minimum-staffing-standards-for-long-term-care-facilities); [AHA](https://www.aha.org/news/headline/2025-12-02-cms-repeals-minimum-staffing-requirements-skilled-nursing-long-term-care-facilities); [Manatt](https://www.manatt.com/insights/insight/trump-administration-repeals-minimum-staffing-standards-for-long-term-care-facilities); [Becker's](https://www.beckershospitalreview.com/post-acute/cms-scraps-24-hour-rn-rule-for-nursing-facilities); 8h/day federal RN rule per [PMC7328494](https://pmc.ncbi.nlm.nih.gov/articles/PMC7328494). [uncertain: whether the interim final rule was finalized in 2026]
- KFF, using March 2024 Care Compare data from Q3 2023 PBJ, estimated that about 19% of facilities met all three HPRD minimums. About 60% met 3.48 total. KFF did not assess 24/7 RN because PBJ lacks shift timing. ASPE (May 2024 data) estimated that about 50% met 0.55 RN and 59% met 3.48 total. — [KFF](https://www.kff.org/medicaid/a-closer-look-at-the-final-nursing-facility-rule-and-which-facilities-might-meet-new-staffing-requirements/); [ASPE](https://aspe.hhs.gov/sites/default/files/documents/8e343af705b07063ad7effcc84ba370a/nurse-staffing-estimates-us-nhs.pdf) [uncertain: KFF's per-component RN percentage was garbled in the search summary]
- Care Compare may assign a 1-star staffing rating to facilities that report no RN onsite on some days, fail to submit PBJ data, or submit data that cannot be verified. — [Medicare.gov staffing](https://medicare.gov/care-compare/resources/nursing-home/staffing)
- The staffing case-mix methodology was updated starting with the April 2024 refresh, and CMS publishes a RUG-IV grouper for staffing case-mix adjustment. — [CMS FSQRS page](https://www.cms.gov/Medicare/Provider-Enrollment-and-Certification/CertificationandComplianc/FSQRS)
  - My understanding of the formula is: adjusted = (reported ÷ case-mix expected) × national average. — [uncertain: not verified in the current Technical Users' Guide; the PDF could not be parsed]

### Inferences
- **Comparator.** For a facility-to-facility comparison, case-mix adjusted RN HPRD is the right field because it normalizes for differences in resident acuity. Two caveats apply:
  - The 2024 rule's 0.55 and 3.48 values and the 2001 study's 0.75 apply to reported (unadjusted) hours. Do not label a facility "below the federal minimum" based on adjusted hours. Show adjusted hours for ranking and reported hours for any statement against 0.55 or 0.75.
  - Adjusted hours describe facility-wide averages. They say nothing about the hours a particular high-acuity patient will receive, or about night and weekend coverage.
- **Cutoff.** The local Q1 is 0.49 adjusted, below both 0.55 and 0.75, so a bottom-quartile flag (below about 0.49) roughly coincides with "below the repealed federal RN floor." That makes it a defensible, explainable demo threshold.
  - A second tier, "below 0.75 reported RN HPRD (CMS 2001 harm threshold)," would flag roughly half or more of the NYC facilities, since the local median is 0.65. Use it as context, not as a flag.
  - Suggested demo labels: below 0.49 adjusted = "Low RN staffing, review"; 0.49 to 0.75 = "Below the 2001 study's RN level"; 0.75 or higher = no flag.
- **Fit for a patient who needs RN assessment every 12 hours.** The patient needs licensed-nurse assessment at least twice a day, and federal rules only guarantee an RN for 8 hours a day. A low-RN facility is therefore a plausible risk. It is still not a contraindication on its own, because LPNs can perform many monitoring tasks under RN supervision depending on scope of practice. [uncertain: NY scope-of-practice details were not researched]

### Gaps
- I found no study that isolates RN HPRD effects specifically for short-stay, high-acuity Medicare SNF patients using modern PBJ data. The short-stay evidence (Ganz) is from the 2000s, and Neuman 2014 found no adjusted association for staffing stars (see the star ratings section).
- I could not verify the Konetzka or Castle reviews within the time limit.
- I could not verify the current Technical Users' Guide (July or September 2026) text for the case-mix formula or staffing cut points.

## Weekend RN staffing and staff turnover as risk signals

### Takeaway
CMS added weekend staffing and turnover to Care Compare in January 2022 and to the staffing star rating in July 2022. CMS states that higher turnover is associated with lower quality. Evidence on staffing instability supports these as secondary signals. They are reasonable "context or soft flag" fields, not hard stops.

### Cited Findings
- CMS began posting weekend staffing and turnover on Care Compare in January 2022 and added both to the staffing rating in July 2022. — [CMS press release, 2022-01-26](https://www.cms.gov/newsroom/press-releases/advance-information-quality-care-cms-makes-nursing-home-staffing-data-available); [CMS press release, 2022-07-27](https://www.cms.gov/newsroom/press-releases/cms-enhances-nursing-home-rating-system-staffing-turnover-data); [QSO-22-08-NH](https://health.wyo.gov/wp-content/uploads/2022/01/QSO-22-08-NH-final-1.pdf)
- CMS says its research shows higher nurse turnover is associated with lower quality of care, and that facilities with lower turnover tend to have higher overall ratings. — [CMS July 2022 release](https://www.cms.gov/newsroom/press-releases/cms-enhances-nursing-home-rating-system-staffing-turnover-data); [CMS fact sheet](https://www.cms.gov/newsroom/fact-sheets/updates-care-compare-website-july-2022)
- Staffing instability (day-to-day variation) in 14,717 nursing homes was associated with worse quality measures. The signal was strongest for LPN and CNA instability and weaker for RNs. CNA instability had the strongest link to short-stay function. — [PMC9856742](https://pmc.ncbi.nlm.nih.gov/articles/PMC9856742)
- Proposed instability measures add information not captured by the current staffing star. — [PMC11646700](https://pmc.ncbi.nlm.nih.gov/articles/PMC11646700/); [UChicago](https://knowledge.uchicago.edu/record/14279/files/Incorporating-staffing-instability-in-the-nursing-home-Five-Star-Staffing-Composite.pdf)
- In a Florida study, licensed-nurse retention was associated with lower 30-day rehospitalization, but licensed-nurse turnover itself was not significantly related. — [PMC search result, via the RN staffing search above; see escholarship](https://escholarship.org/uc/item/40f1q123) [uncertain: exact source mapping for this Florida finding]
- HHS OIG (2021) said staffing data on Care Compare would be more useful with turnover and tenure, as federal law requires. — [OIG](https://oig.hhs.gov/reports/all/2021/cms-use-of-data-on-nursing-home-staffing-progress-and-opportunities-to-do-more/)

### Inferences
- Weekend staffing matters because short-stay admissions often arrive on Friday and over the weekend. A high-acuity patient's first 48 to 72 hours may fall on the lowest-staffed days. This is a plausible mechanism but was not found tested in the literature. [uncertain]
- Suggested demo use:
  - Flag when the weekend-to-weekday RN ratio is in the local bottom decile, or when weekend RN HPRD is in the bottom quartile.
  - Flag when total nurse turnover or RN turnover is in the local top quartile.
  - Show both as "review" chips, never as exclusions.

### Gaps
- I found no published effect size linking the Care Compare weekend RN field specifically to short-stay readmission.
- I could not confirm the exact point allocation for turnover and weekend measures in the current staffing rating.

## Discharge to Community (DTC) and Potentially Preventable Readmissions (PPR): how categories work; using "Worse than national" as a flag

### Takeaway
Both are claims-based, risk-adjusted SNF QRP outcome measures that cover the population of interest (Medicare FFS short-stay). That makes them more relevant to short-stay patients than most MDS-based measures. A "Worse than national" category signals a statistically distinguishable underperformer, which makes DTC "worse" a defensible soft flag. PPR "worse" is rare (7 of 439), so it is high-specificity but low-sensitivity.

### Cited Findings
- DTC success means the patient was discharged to home or community, was alive, and had no unplanned hospital or LTCH admission in the 31 days after SNF discharge. — [CMS FY17 SNF QRP measure specs](https://cms.gov/Medicare/Quality-Initiatives-Patient-Assessment-Instruments/NursingHomeQualityInits/Downloads/Measure-Specifications-for-FY17-SNF-QRP-Final-Rule.pdf); [CMS 2018 fact sheet](https://www.cms.gov/newsroom/fact-sheets/skilled-nursing-facility-snf-quality-reporting-program-qrp-data-nursing-home-compare)
- DTC is a risk-standardized rate. It is calculated as predicted successful discharges divided by expected successful discharges if the same patients went to an average SNF, multiplied by the national mean rate. — [CMS DTC technical specification](https://www.cms.gov/files/document/dtc-technicalspecificationreport-snf-pdf.pdf)
- The 2018 national DTC rate was 48.57%. The measure is claims-based. — [CMS 2018 fact sheet](https://www.cms.gov/newsroom/fact-sheets/skilled-nursing-facility-snf-quality-reporting-program-qrp-data-nursing-home-compare)
- CMS changed the DTC performance-category method to match the PPR measures. CMS said the change gives greater variation in categories and helps identify providers that perform considerably worse or better than the national rate. — [CMS QRP public reporting](https://cms.gov/Medicare/Quality-Initiatives-Patient-Assessment-Instruments/NursingHomeQualityInits/Skilled-Nursing-Facility-Quality-Reporting-Program/SNF-Quality-Reporting-Program-Public-Reporting.html) (per search summary of a 2019 CMS fact sheet)
  - My understanding is that the method uses a bootstrapped 95% interval around the facility's risk-standardized rate. A facility is "worse" when the interval lies entirely on the unfavorable side of the national rate. — [uncertain: not verified in a primary document; HHS PDF returned 403]
- PPR is a risk-standardized rate of unplanned, potentially preventable readmissions within 30 days after SNF discharge, excluding planned readmissions. It was mandated by IMPACT Act / PAMA-era legislation. A within-stay version (SNF WS PPR) exists for SNF VBP. — [CMS SNFPPR summary](https://www.cms.gov/Medicare/Quality-Initiatives-Patient-Assessment-Instruments/Value-Based-Programs/Other-VBPs/SNFPPR-Measure-Summary.pdf); [SNF WS PPR spec](https://www.cms.gov/files/document/snfvbp-snfwsppr-draft-technical-measure-specification.pdf)
- In 2018, CMS initially withheld public reporting of SNF PPR pending additional testing. — [CMS 2018 fact sheet](https://www.cms.gov/newsroom/fact-sheets/skilled-nursing-facility-snf-quality-reporting-program-qrp-data-nursing-home-compare)
- CMS lists a January 2027 Care Compare refresh for SNF QRP scores. — [CMS SNF QRP public reporting](https://www.cms.gov/medicare/quality/snf-quality-reporting-program/public-reporting)

### Inferences
- Because the categories are significance-based, "No different" does not mean "good." Small facilities with wide intervals default to "No different." The UI should show the risk-standardized rate and the national rate, not just the category.
- DTC "worse" (91 of 439, 21%) is the most informative outcome flag for short-stay patients. It directly measures the outcome the transition tool cares about: getting home without rehospitalization or death. Recommended demo use is a soft "review" flag.
- PPR "worse" (7 of 439) can be a stronger flag, such as "strong caution," because it is rare and outcome-based. Its low prevalence means most risky facilities will not be caught by it.
- Both measures use lagged multi-year Medicare FFS claims (DTC is typically a 2-year window [uncertain]), so they may not reflect current operations. Data periods should be shown.

### Gaps
- I could not retrieve the primary text defining the interval method, the minimum denominator (I believe low-volume SNFs are suppressed or "too few"), or the current reporting window. [uncertain]

## Special Focus Facility program and abuse icon: meaning and hard-stop justification

### Takeaway
SFF status is CMS's own designation for a small number of persistently poor performers, about 88 slots nationally. SFFs get more frequent surveys and no star rating. That makes SFF status the most defensible near-hard-stop in the dataset: "do not auto-recommend, require explicit override." The abuse icon reflects recent abuse or neglect citations at harm or potential-harm level. It is a strong safety signal suited to a "require review/acknowledgement" gate, but it is based on citations, which are posted immediately, possibly while still disputed. Hard-excluding a facility on the icon alone is a policy choice, not an evidence-based one.

### Cited Findings
- CMS does not display star ratings for SFFs on Care Compare. It shows an SFF icon and text instead. — [QSO-23-01-NH revised 2026-01-28](https://www.cms.gov/files/document/qso-23-01-nh-revised-2026-01-28.pdf)
- The January 2026 revision adds language on termination for facilities cited for Immediate Jeopardy on two surveys while in the SFF program. — [QSO-23-01-NH revised 2026-01-28](https://www.cms.gov/files/document/qso-23-01-nh-revised-2026-01-28.pdf) [uncertain: full wording not read]
- CMS posts monthly SFF and candidate lists. The latest found is October 2026. — [SFF list Oct 2026](https://www.cms.gov/files/document/sff-posting-candidate-list-october-2026.pdf)
- HHS OIG (2025) reports that the SFF program has 88 slots at any time and that most SFFs did not sustain improvements after leaving the program. — [OIG OEI-01-23-00052 snapshot](https://www.aapc.com/codes/webroot/upload/general_pages_docs/document/OEI-01-23-00052.pdf) (companion report OEI-01-23-00050)
- A secondary summary says a facility will not graduate from SFF with more than 13 deficiencies or any deficiency at scope/severity "F" or higher. — [McDermott](https://www.mwe.com/?p=225996) [uncertain: secondary source; check the current QSO memo]
- Care Compare shows the abuse icon next to facilities recently cited for resident harm or potential harm from abuse or neglect. The definition of abuse covers verbal, sexual, physical, and mental abuse. — [Medicare.gov preventing abuse](https://medicare.gov/care-compare/resources/nursing-home/preventing-abuse)
- CMS posts citations to Care Compare upon issuance, with a flag if disputed, instead of waiting for dispute resolution. — [QSO-23-01-NH](https://www.cms.gov/files/document/qso-23-01-nh-revised-2026-01-28.pdf) (per search summary)
- My understanding of the icon criteria: harm-level abuse citation in the past year, or potential-harm abuse citations in each of the past two years. Facilities with the icon are capped on the health inspection star. — [uncertain: not verified in the current Technical Users' Guide]

### Inferences
- Suggested demo policy:
  - **SFF:** block, meaning excluded from default ranking and shown only with an explicit planner override plus a documented reason.
  - **SFF candidate:** strong caution.
  - **Abuse icon:** a required acknowledgement gate, not a silent exclusion.
- Rationale: the tool should support, not replace, discharge-planner judgment. CMS patient-choice rules for SNF selection also argue against silently hiding certified facilities. [uncertain: hospital discharge-planning patient-choice requirements (42 CFR 482.43) were not researched here]

### Gaps
- I could not find outcome studies that specifically show short-stay readmission or mortality differences at abuse-icon facilities.

## Star ratings: limitations for short-stay patients

### Takeaway
The overall star rating is a weak basis for short-stay facility fit:
- In the main national study (Neuman, Wirtalla, Werner, JAMA 2014), star-rating associations with 30-day readmission or death largely disappeared after adjustment.
- The quality measure (QM) and staffing components rely heavily on self-reported data, which has documented inflation and underreporting.
Stars should be shown as context, not used as flags. The exception is 1-star staffing, which can indicate missing RN days or unverifiable PBJ data.

### Cited Findings
- Neuman MD, Wirtalla C, Werner RM. *JAMA* 2014;312(15):1542–1551.
  - Sample: 1,530,824 Medicare discharges (Sept 2009 to Aug 2010) from 3,537 hospitals to 14,251 SNFs, with hospital fixed effects.
  - Outcome: 30-day readmission or death of about 23%.
  - Staffing stars: unadjusted 25.5% (1★) vs 19.8% (5★); adjusted 23.6% vs 23.1% (p=0.084).
  - Inspection stars: adjusted 23.7% vs 23.0% (p<0.001), a small difference.
  - Pressure-ulcer, pain, and delirium QMs: no clinically meaningful adjusted differences.
  - Authors' conclusion: the measures are "unlikely to serve as a sole basis for large-scale reductions in readmissions."
  - Source: [PMC4203396](https://pmc.ncbi.nlm.nih.gov/articles/PMC4203396)
- A later study of about 1.3 million new SNF Medicare patients (2012–2013) found that admission to a SNF with one more star was associated with lower readmission-related outcomes, robust across specifications. — [NBER w25940](https://www.nber.org/papers/w25940.pdf) [uncertain: whether this NBER paper is the source of that finding was not confirmed; the search grouped several links]
- A review notes mixed findings on star domains and readmission across studies. — [PMC7248645](https://pmc.ncbi.nlm.nih.gov/articles/PMC7248645) [uncertain: exact paper identity]
- Self-reported inflation:
  - The share of homes with 5 stars on self-reported QMs rose from 11% (2009) to 25% (2013).
  - Self-reported QM ratings were not associated with inspection ratings in the same or following year.
  - An estimated 6% to 12.5% of homes inflate self-reports.
  - Source: [Brookings](https://www.brookings.edu/articles/five-star-ratings-for-sub-par-service-evidence-of-inflation-in-nursing-home-ratings/)
- MDS underreporting:
  - Only 57.5% of claims-identified major-injury falls were reported on the MDS item used by Nursing Home Compare. — [PMC search result](https://pmc.ncbi.nlm.nih.gov/articles/PMC7080404) [uncertain: exact source mapping]
  - Claims-based infection measures correlate poorly with CMS ratings. — [UChicago](https://knowledge.uchicago.edu/record/6542/files/Accuracy-of-infection-reporting-in-US-nursing-home-ratings.pdf)
- CMS froze four QMs and updated staffing case-mix starting April 2024. — [CMS FSQRS](https://www.cms.gov/Medicare/Provider-Enrollment-and-Certification/CertificationandComplianc/FSQRS)

### Inferences
- Use the overall star rating only as display context.
- Prefer claims-based outcome measures (DTC, PPR, short-stay rehospitalization or ED visit, SNF HAI) over MDS self-reported measures for short-stay flags, because claims are harder to game.
- A 1-star staffing rating is worth checking because it may reflect missing RN days or unverified PBJ data.

### Gaps
- I did not verify a Konetzka or Werner paper specifically showing that the overall rating "misses" short-stay quality beyond Neuman 2014.

## Short-stay QM rating, falls with major injury, new/worsened pressure ulcers, and HAI requiring hospitalization: context vs flags

### Takeaway
These are best treated as context, with one exception. The SNF HAI-requiring-hospitalization measure is claims-based and risk-adjusted with a significance-based category (26 of 439 "worse"). It is relevant to high-acuity patients and is a reasonable soft flag. MDS-based measures (falls with major injury, pressure ulcers) are subject to underreporting (see the 57.5% falls figure above) and should be shown as rates relative to the state or national rate, not as flags.

### Cited Findings
- MDS falls underreporting: 57.5% capture. — [PMC7080404](https://pmc.ncbi.nlm.nih.gov/articles/PMC7080404) [uncertain: exact source mapping]
- Neuman 2014 found no clinically meaningful adjusted association between pressure-ulcer QM performance and 30-day readmission or death. — [PMC4203396](https://pmc.ncbi.nlm.nih.gov/articles/PMC4203396)
- The SNF HAI measure is a claims-based SNF QRP measure of infections acquired in the SNF that result in hospitalization. Categories are assigned by comparison to the national rate. — [CMS SNF QRP measures page](https://cms.gov/Medicare/Quality-Initiatives-Patient-Assessment-Instruments/NursingHomeQualityInits/Skilled-Nursing-Facility-Quality-Reporting-Program/SNF-Quality-Reporting-Program-Measures-and-Technical-Information.html) [uncertain: HAI specification not opened]

### Inferences
- Demo policy:
  - **HAI "worse":** soft flag, especially for patients with lines, wounds, or immunosuppression.
  - **Short-stay QM star, falls, pressure ulcers:** context only, with the data period and the caveat that they are facility-reported.
- The new/worsened pressure ulcer measure could be promoted to a soft flag for patients admitted with wounds. There is no direct evidence for that rule, so it should be labeled a demo heuristic.

### Gaps
- I found no evidence quantifying the predictive validity of the short-stay QM star for individual short-stay patient outcomes.

## Specialty capability matching and language concordance

### Takeaway
I found no SNF-specific study on language-concordant care. The best evidence is from home health:
- Limited-English-proficiency (LEP) patients have higher readmission rates.
- Nurse language concordance combined with continuity is associated with the lowest readmission risk.
Language match is therefore a reasonable "fit" preference supported by indirect evidence. It is not a safety flag. Care Compare does not publish language capability, so that data would come from another source.

### Cited Findings
- About 90,000 home health patients: crude readmission was 20.4% for LEP patients vs 18.5% for English-preferring patients (p<0.001). — [PMC9282680](https://pmc.ncbi.nlm.nih.gov/articles/PMC9282680)
- *Medical Care* study of 22,103 home health patients (Spanish, Korean, Chinese, Russian speakers): the lowest readmission risk was seen with both high nurse continuity and language concordance. — [PubMed 37561604](https://www.pubmed.ncbi.nlm.nih.gov/37561604); [NYU Nursing summary](https://nursing.nyu.edu/node/78641)
- Hospital-setting LEP readmission evidence exists, with mixed findings. — [PMC6806440](https://pmc.ncbi.nlm.nih.gov/articles/PMC6806440) [uncertain: details not read]

### Inferences
- For the NYC demo, language match is a ranking boost or "fit" chip, not an exclusion. Wherever the language-capability data comes from, it should be labeled as facility-reported or mocked.
- Specialty capability matching (IV therapy, wound vac, dialysis, trach) is a feasibility gate grounded in operational logic, not in Care Compare evidence. Care Compare does not reliably publish these capabilities. [uncertain]

### Gaps
- I found no SNF-specific language-concordance outcome study.
- I found no evidence base linking Care Compare fields to specialty capability.

---

### Summary of proposed demo flag tiers (all labeled "demo thresholds")

| Signal | Field | Tier | Basis |
|---|---|---|---|
| SFF | SFF status | Block (override with reason) | CMS designation of persistent poor performers |
| SFF candidate | Candidate list | Strong caution | CMS list |
| Abuse icon | Abuse icon | Acknowledge gate | Recent harm or potential-harm abuse citations |
| PPR worse | S_004 category | Strong caution | Claims-based, significance-tested, rare (7/439) |
| DTC worse | S_005 category | Review | Claims-based outcome directly relevant to short stay (91/439) |
| HAI worse | HAI category | Review (higher weight for lines and wounds) | Claims-based (26/439) |
| Low RN | Adjusted RN HPRD < 0.49 (local Q1) | Review | Harrington 2020 review; near the repealed 0.55 floor |
| Weekend RN / turnover | Weekend RN HPRD, turnover | Context or review | CMS 2022 addition; instability literature |
| Stars, MDS QMs | Overall/QM stars, falls, pressure ulcers | Context only | Neuman 2014; self-report inflation |
| Language | External data | Fit boost | Home health evidence only |
