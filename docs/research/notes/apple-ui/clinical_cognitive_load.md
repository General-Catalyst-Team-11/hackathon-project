# Evidence-based clinical UI for reducing nurse and care-manager cognitive load (Handoff Witness)

Scope note: researched 2026-12-05 with about 18 tool calls. Several primary PDFs (NISTIR 7865 full text, the Amershi CHI 2019 table, the Checklist Manifesto) could not be read directly this session; items drawn from them without full-text confirmation are marked [uncertain]. "Design rules" under Inferences are my synthesis, not quotes from sources.

## Q1. Cognitive load and EHR usability (NIST, ONC, AMIA/JAMIA, nursing studies): density, progressive disclosure, one primary action, task-oriented layouts, nurse workflow

### Takeaway
The evidence points to scattered, fragmented information and interruptions as the main sources of nurse cognitive load, more than raw quantity of data. NIST's guidance frames usability as a patient-safety issue that should be checked by expert review plus testing with realistic users on critical tasks. The design goal is task-ordered, consolidated information that is shown when needed, not simply less information.

### Cited Findings
- NISTIR 7804 (Feb 2012) defines the EHR Usability Protocol: (1) analysis of how the application functions, (2) expert review against clinical and human-factors principles, and (3) summative validation testing with representative users on realistic tasks. Its aim is a UI "free from critical usability issues" that supports error-free interaction. — [NIST news release](https://www.nist.gov/news-events/news/2012/03/nist-releases-technical-guidance-evaluating-electronic-health-records); [NISTIR 7804 PDF](https://nvlpubs.nist.gov/nistpubs/ir/2012/NIST.IR.7804.pdf)
- NISTIR 7804-1 gives the empirical rationale for critical, patient-safety-related usability guidelines and for validation-testing requirements ("safety-enhanced design"). — [NISTIR 7804-1](https://www.nist.gov/document/nistir7804-1werb100615pdf)
- NISTIR 7865 (Lowry et al., 2012) addresses EHR usability for pediatric care, with recommendations for critical user interactions. Its specific rules were not retrieved. [uncertain on contents] — [NIST page](https://www.nist.gov/node/580631)
- NIST GCR 15-996, "Technical Basis for User Interface Design of Health IT," covers user-centered design methods and EHR interface design principles. — [NIST GCR 15-996](https://nvlpubs.nist.gov/nistpubs/gcr/2015/NIST.GCR.15-996.pdf)
- NISTIR 7952 summarizes a workshop on workflow design for patient safety in EHRs. — [NISTIR 7952](https://nvlpubs.nist.gov/nistpubs/ir/2013/NIST.IR.7952.pdf)
- An integrative review of the EHR's effect on nurses' cognitive work found that navigating volumes of information was challenging and that information felt scattered and fragmented. Nurses saw the EHR as getting in the way of contextualizing and synthesizing information. — [PubMed 30939418](https://pubmed.ncbi.nlm.nih.gov/30939418/)
- A survey of 304 ED nurses found a statistically significant but weak negative relationship between cognitive load and unintended EHR consequences. EHR-related patient safety threats occurred about weekly to monthly. — [U Arizona record](https://experts.arizona.edu/en/publications/unintended-consequences-of-the-electronic-health-record-and-cogni/)
- An ED time-and-motion study using NASA-TLX found that cumbersome navigation of information scattered across the EHR slows cognitive processing. — [PMC11216543](https://pmc.ncbi.nlm.nih.gov/articles/PMC11216543/)
- A 2023 BMC Nursing study examined how frequent interruptions affect nurses' mental workload and performance on EHR tasks. — [BMC Nursing s12912-023-01209-9](https://link.springer.com/10.1186/s12912-023-01209-9)
- The UTHealth/NCCD EHR usability guideline on minimalism: "The EHR should only present information that is needed by users. Displaying too much irrelevant information may distract users and therefore diminish the relative visibility of important information." — [UTHealth SBMI guideline](https://sbmi.uth.edu/nccd/ehrusability/design/guidelines/Principles/minimal.htm)
- NN/g: progressive disclosure means showing the most important options first and deferring the rest. It improves learnability, efficiency, and error rate. — [NN/g Progressive Disclosure](https://www.nngroup.com/articles/progressive-disclosure/)
- An ethnographic study of inpatient providers (Applied Clinical Informatics, 2020) found the difficulty lies in assembling a clinical picture. It proposed abstraction-based displays that let clinicians adjust the level of detail, and it favored showing context over filtering data out. — [ACI 10.1055/s-0040-1716746](https://www.thieme-connect.com/products/ejournals/html/10.1055/s-0040-1716746); [PubMed 33086396](https://pubmed.ncbi.nlm.nih.gov/33086396/)

### Inferences
- Rule DO: Order the in-call screen by the nurse's task: brief, then listen, then confirm items, then approve. Do not organize it by data type.
- Rule DO: Put everything needed during the call on one consolidated surface: who is calling, the patient, the current checklist item, and the latest transcript lines. The literature flags fragmentation across screens as a main driver of load.
- Rule DO: Use progressive disclosure for secondary detail, such as the full transcript history, audio timestamps, and model metadata. Keep one tap to reveal it.
- Rule DO: Give each mode one visually dominant primary action. During the call that is "End call / review"; at review it is "Approve and save to chart". Secondary actions should be visibly quieter. One primary action per screen is an NN/g-style heuristic; I found no clinical RCT supporting it specifically.
- Rule DON'T: Hide information the nurse needs to judge correctness (source quote, speaker, time) behind menus at the approval moment.
- For validation, plan a small NISTIR 7804-style evaluation: expert heuristic review, then think-aloud testing on critical tasks (completing the checklist and approving the save). Use NASA-TLX for workload and SUS for usability, which are the instruments used in the cited nursing studies.

### Gaps
- No study was found that specifically measures nurse cognitive load during phone calls with caregivers while using a live-transcript UI.
- The full text of NISTIR 7865 and GCR 15-996 guideline lists was not retrieved, so specific numbered rules (font sizes, density thresholds) are not cited here.

## Q2. Alert fatigue: interruptive vs passive, severity tiering, color, and showing "still needs review" without overwhelming

### Takeaway
Override rates for conventional interruptive alerts are very high, around 73 to 91% in cited studies. Tiering by severity, with only the highest tier interruptive, is associated with much better compliance. Human-factors principles (Phansalkar) call for distinct, prioritized, color-blind-safe signaling with signal words, and they warn about habituation.

### Cited Findings
- Tiered vs non-tiered drug-drug interaction (DDI) alerts, inpatient (Paterno et al., JAMIA 2009): compliance was 29% at the tiered site vs 10% at the non-tiered site. 100% of the most severe alerts were accepted at the tiered site vs 34% at the non-tiered site. — [JAMIA 16(1):40](https://academic.oup.com/jamia/article/16/1/40/865495); [PMC2605599](https://pmc.ncbi.nlm.nih.gov/articles/PMC2605599)
- Inpatient overrides (JAMIA 2018): 73.3% of allergy, DDI, and duplicate-drug alerts were overridden. About 60% of overrides were appropriate. — [JAMIA 25(5):476](https://academic.oup.com/jamia/article/25/5/476/4569609)
- In a study of structured override reasons for DDI alerts, the overall override rate was 91%. Many reasons cited alert inaccuracy, a specificity problem. — [PMC7646870](https://pmc.ncbi.nlm.nih.gov/articles/PMC7646870) [uncertain: exact paper matched to this figure via search summary]
- Ambulatory tiering (AMIA Proceedings 2005): only critical-high alerts were interruptive, 71% of alerts became non-interruptive, and interruptive alerts had a 67% acceptance rate. — [PMC1560718](https://pmc.ncbi.nlm.nih.gov/articles/PMC1560718)
- Phansalkar et al. (JAMIA 2010) identified 11 human-factors principles for medication alerts: alarm philosophy, false alarms, placement, visibility, prioritization, color, learnability and confusability, textual information, habituation, mental models, and proximity of task components. — [PMC2995688](https://pmc.ncbi.nlm.nih.gov/articles/PMC2995688)
- The 2014 follow-up evaluation instrument asks whether the alert area is distinguishable from the rest of the screen by background, border, highlighting, or bold. It asks whether dark text on light is used, and whether prioritization uses colors beyond red and green to accommodate color-blind users. It treats a signal word that conveys severity as a separate, non-visual component. — [PMC4173170](https://pmc.ncbi.nlm.nih.gov/articles/PMC4173170)
- A sepsis-alert design paper recommends a limited, clearly distinguishable color palette and adds texture for color-blind users. — [PMC6851411](https://pmc.ncbi.nlm.nih.gov/articles/PMC6851411) [uncertain: matched via search summary]
- A 2024 style guide for interruptive alerts covers format, typography, color coding, title brevity, patient identification, and introductory text. — [Thieme ACI 10.1055/a-2508-7039](https://www.thieme-connect.de/products/ejournals/pdf/10.1055/a-2508-7039.pdf)
- NN/g: "Do not use confirmation dialogs for routine actions," because frequent prompts teach users to ignore them ("cry wolf"). — [NN/g Confirmation Dialogs](https://www.nngroup.com/articles/confirmation-dialog/)

### Inferences
- Rule DO: Use three tiers at most for item status. (1) Passive, inline: "Verified" with a quote attached. (2) Passive but persistent: "Needs your review," for low-confidence matches, unanswered items, or contradictory quotes. (3) Interruptive only for safety-critical, time-bound cases, such as a caregiver mentioning a red-flag symptom, if the product supports that at all.
- Rule DO: Encode status with color plus icon plus text label, for example a check plus "Verified", a dot plus "Needs review", an empty ring plus "Not discussed". Never use color alone, and do not rely on a red/green pair.
- Rule DO: Show "still needs review" as a count in a persistent progress area ("2 need review") plus inline markers on the items. Do not use modal popups during the call.
- Rule DON'T: Interrupt a live call with modals for AI-filled items. Habituation research predicts nurses will learn to dismiss them.
- Rule DO: Use a calm palette in which saturated color is reserved for the "needs review" tier and true warnings. If everything is colored, nothing stands out (Phansalkar's prioritization and visibility principles).

### Gaps
- No evidence was found on alert tiering in AI-documentation (scribe) interfaces specifically. The tiering evidence comes from medication alerts and is extrapolated.
- No retrieved source gives icon-specific guidance from Phansalkar.

## Q3. Human-AI interaction guidance for AI suggestions with verification: provenance, confidence, what the AI did not do, automation bias

### Takeaway
Amershi's guidelines, PAIR, and ONC's HTI-1 converge: make clear what the AI can do and how well it does it, show why (the source), make correction and dismissal efficient, and aim for calibrated rather than maximal trust. Automation-bias research shows that wrong advice causes commission errors. Mitigators include user accountability, placement of advice, and confidence information, and the effect worsens under high workload.

### Cited Findings
- Amershi et al., CHI 2019: 18 human-AI guidelines, synthesized from 150+ recommendations and validated by 49 practitioners against 20 products. They are grouped into Initially, During interaction, When wrong, and Over time, and the authors say they are not meant as a simple checklist. — [Microsoft Research publication](https://www.microsoft.com/en-us/research/publication/guidelines-for-human-ai-interaction/); [MSR blog](https://www.microsoft.com/en-us/research/blog/guidelines-for-human-ai-interaction-design/)
- The 18 guidelines. G13 to G18 were confirmed by search; G1 to G12 wording is from memory of the paper, [uncertain] verbatim:
  - G1, make clear what the system can do.
  - G2, make clear how well it can do it.
  - G3, time services based on context.
  - G4, show contextually relevant information.
  - G5, match relevant social norms.
  - G6, mitigate social biases.
  - G7, support efficient invocation.
  - G8, support efficient dismissal.
  - G9, support efficient correction.
  - G10, scope services when in doubt.
  - G11, make clear why the system did what it did.
  - G12, remember recent interactions.
  - G13, learn from user behavior.
  - G14, update and adapt cautiously.
  - G15, encourage granular feedback.
  - G16, convey the consequences of user actions.
  - G17, provide global controls.
  - G18, notify users about changes.
  - Source: [MSR project page](https://www.microsoft.com/research/project/guidelines-for-human-ai-interaction/)
- Google PAIR "Explainability + Trust": the goal is calibrated trust. Users should not trust the system in every case but should match trust to its abilities. If, when, and how confidence is shown shapes decisions and trust calibration. Signaling possible error can appropriately lower trust in a specific prediction. In high-stakes settings, do not say "what" without "why". — [PAIR Explainability + Trust](https://pair.withgoogle.com/chapter/explainability-trust/)
- ONC HTI-1 (final January 2024), Decision Support Interventions (§170.315(b)(11)): developers of certified health IT must make source attributes available to users as a plain-language description "via direct display, drill down, or link out". Users must be told whether demographic, SDOH, or health-assessment data are used. Predictive DSI attributes cover design, development, training, and evaluation, aligned with FDA. — [ONC DSI Criterion Resource Guide](https://www.healthit.gov/sites/default/files/page/2024-05/DSI-Criterion-Resource-Guide_508.pdf); [HIMSS HTI-1 DSI fact sheet](https://www.himss.org/sites/hde/files/2024-01/hti-1-final-rule-fact-sheet-decision-support-interventions.pdf). Note: any 2025 to 2026 deregulatory amendments to HTI-1 DSI requirements were not checked this session [uncertain].
- Goddard, Roudsari & Wyatt, JAMIA 2012 systematic review of automation bias (74 of 13,821 papers included). Mediators include user experience, trust and confidence, workload, task complexity, and time pressure. Mitigators include training, emphasizing user accountability, where advice is placed on screen, and updated confidence levels attached to output. — [PMC3240751](https://pmc.ncbi.nlm.nih.gov/articles/PMC3240751); [JAMIA 19(1):121](https://academic.oup.com/jamia/article/19/1/121/732254)
- A later systematic review on verification complexity found automation bias associated with the degree of cognitive load in decision tasks. — [Macquarie record](https://researchers.mq.edu.au/en/publications/automation-bias-and-verification-complexity-a-systematic-review/)
- A secondary source reports that Goddard found incorrect decision support increased commission errors by 26%. Not verified against the original. [uncertain]
- Ambient AI scribe context: a multisite QI study (JAMA Netw Open, Oct 2025) found burnout fell from 51.9% to 38.8% after 30 days, with reduced note-related cognitive load. A UChicago cohort found less EHR time among AI scribe users. A JAMIA 2026 qualitative content analysis of what clinicians edit in AI drafts calls for consistent review routines; only the abstract fragment was seen [uncertain on details]. — [JAMA Netw Open 2839929](https://jamanetwork.com/journals/jamanetworkopen/fullarticle/2839929); [PMC12371510](https://pmc.ncbi.nlm.nih.gov/articles/PMC12371510); [PubMed 42118974](https://pubmed.ncbi.nlm.nih.gov/42118974/)

### Inferences
- Rule DO (G1, G2): Put a short, persistent capability statement in the brief, for example "On-device AI suggests checklist answers only from quotes in this call. It does not diagnose or add information." Keep it as plain language with no model jargon.
- Rule DO (G11, PAIR "why", HTI-1 "direct display or drill down"): Show every AI-filled item with its verbatim quote, speaker label (Caregiver or Nurse), and timestamp, and let a tap jump to that point in the transcript. Provenance should be visible by default at review, not hidden.
- Rule DO: Show what the AI did not do. Items with no supporting quote stay "Not discussed"; the AI never infers them. List them explicitly at review, for example "3 items not discussed in this call".
- Rule DO (G9, G8): One-tap actions on each item for Accept, Edit, or Reject/clear. Editing the quote mapping should be faster than retyping.
- Rule DO (calibrated trust): Prefer categorical match strength, such as "Exact quote" vs "Paraphrase match, check", over numeric percentages. Low confidence should route the item into the "Needs review" tier. That pairing is my inference from PAIR and Goddard's "confidence attached to output" mitigator.
- Rule DO (accountability mitigator): At approval, state that the nurse is the author of record and that AI suggestions are not chart content until she approves.
- Rule DON'T: Pre-check items as "done" in the same visual style as nurse-confirmed items. Distinguish AI-suggested from nurse-confirmed states visually and textually.
- Because automation bias rises with cognitive load, the live-call screen should defer verification to the review step where possible. During the call, show suggestions passively; do not ask for confirmations.

### Gaps
- I could not render the Amershi PDF to confirm verbatim wording of G1 to G12.
- No FDA document specific to non-device AI documentation tools was retrieved. FDA's CDS guidance (2022) and transparency principles for ML-enabled devices (2024) were not fetched this session [uncertain].
- No published RCT was found comparing quote-level provenance displays vs none in AI scribe review.

## Q4. Bilingual and limited-English-proficiency (LEP) contexts: Spanish transcript, translation as secondary, language labels

### Takeaway
Direct evidence on UI design for a nurse following a Spanish transcript was not found. What exists shows that making language preference visible in the EHR increases appropriate interpreter use, that EHR changes can hide language preference, and that LEP patients face safety disparities. Design rules here are inference.

### Cited Findings
- Putting a patient's language preference in the admission-note one-liner was associated with more interpreter encounters. The authors suggest it works alongside existing EHR flags. — [PubMed 42015280](https://pubmed.ncbi.nlm.nih.gov/42015280/)
- After an EHR go-live, ED providers could no longer see language-assistance preferences recorded at registration, which disrupted practice. — [eScholarship ED study](https://escholarship.org/content/qt96g8b1qm/qt96g8b1qm.pdf)
- Patients with non-English language preference reported English-only phone communication from specialty clinics. The authors call for standardized interpreter access on calls. — [PMC (pmid 38961015)](https://pmc.ncbi.nlm.nih.gov/articles/pmid/38961015)
- Hospitalized LEP patients face significant safety and outcome disparities; bedside interpreter phones were studied for discharge preparedness. — [PMC5732033](https://pmc.ncbi.nlm.nih.gov/articles/PMC5732033)
- A 2025 systematic review found LEP patients use telemedicine less and that it may widen disparities. — [PMC12638763](https://pmc.ncbi.nlm.nih.gov/articles/PMC12638763/)

### Inferences
- Rule DO: Show the call language and the caregiver's preferred language prominently in the call header, for example "Caregiver: Spanish · Interpreter: none/phone". This matches evidence that visible language flags change behavior.
- Rule DO: Present the original-language utterance as primary, since it is the evidentiary source, with the English translation directly beneath in smaller, secondary-weight text labeled "Machine translation". Quotes saved as evidence should keep the original text plus the translation, each with a language tag (ES/EN).
- Rule DO: Label translation uncertainty. Machine translation should never silently replace the verbatim quote in the chart.
- Rule DON'T: Imply the app replaces a qualified interpreter. The app should not be positioned as an interpreter.
- Provenance rule (from the user's clinical standards): store language, speaker, and timestamp with every quote.

### Gaps
- No peer-reviewed study was found on bilingual transcript layout (side-by-side vs interlinear) for clinicians. Treat the layout choice as a usability-test item.
- Regulatory language-access requirements, such as Section 1557 and qualified-interpreter rules, were not researched here.

## Q5. Glanceability during a live task, checklist design (read-do vs do-confirm), status encoding, minimizing scroll

### Takeaway
Aviation checklist research (Degani and Wiener, NASA) shows that ordering, wording, and level of detail affect compliance, and that a "flow then confirm" pattern (do-confirm) suits experts. The WHO surgical checklist shows short, staged, spoken confirmations improve outcomes. For a live call, the screen should show progress and the next item at a glance, with confirmation deferred.

### Cited Findings
- Degani & Wiener, "Human Factors of Flight-Deck Checklists: The Normal Checklist," NASA TM 177549 (1990), and "Cockpit Checklists: Concepts, Design, and Use," Human Factors 35(2):345 to 359 (1993). — [NASA NTRS](https://ntrs.nasa.gov/citations/19910017830); [Human Factors PDF mirror](https://www.thehumandiver.com/resource_redirect/downloads/sites/3839/themes/2022276/downloads/VauqPYTC8jFaUycRTgrf_Degani_-_Human_Factors_The_Journal_of_the_Human_Factor.pdf)
- Checklist item ordering, wording, and level of detail can affect compliance (citing Degani and Wiener). — [Bolton 2012, IJAP](https://fhsl.eng.buffalo.edu/publications/Bolton2012IJAP.pdf)
- Barshi, Mauro, Degani & Loukopoulos, "Designing Flight Deck Procedures" (NASA/FAA 2016). — [NASA TM 2016 PDF](https://hsi.arc.nasa.gov/publications/Barshi_Procedure_Checklist_Design_NASA_TM_2016.pdf)
- Flow-then-confirm: pilots perform a flow, then run the checklist to confirm critical items. Running only the checklist can miss items not on the list. — [Flight Safety Australia](https://www.flightsafetyaustralia.com/?p=11792)
- WHO Surgical Safety Checklist: a 19-item checklist run at three pause points with oral confirmation. In the 8-hospital study, complications fell by more than a third, surgical-site infections by half, and deaths by nearly half. Gawande said it was hard to tell which items mattered most. — [Harvard Magazine](https://www.harvardmagazine.com/print/24868); [HMS news](https://hms.harvard.edu/news/simple-surgical-checklist-cuts-deaths-40-percent)
- Read-do vs do-confirm terminology and the "5 to 9 killer items" guidance are attributed to Gawande's *The Checklist Manifesto* (2009). Not verified from a primary source this session. [uncertain]

### Inferences
- The nurse's call is a do-confirm task: she runs the conversation naturally (the flow), and the checklist confirms coverage. The UI should not force read-do sequencing (asking items in order). It should let items fill in any order and highlight what is still uncovered.
- Rule DO: Keep a persistent glance strip, visible without scrolling: progress ("5 of 8 covered"), "Next uncovered: Medication changes", "2 need review", and the call timer.
- Rule DO: Keep the checklist short, ideally fitting one viewport at the default size. If it exceeds about 9 items [uncertain heuristic], group it into staged sections like WHO's pause points.
- Rule DO: Use large type for the current or next item and status labels. Combine color, icon, and text for status (see Q2). Auto-scroll the transcript to live with a "Jump to live" control when the nurse scrolls back. Never yank her scroll position.
- Rule DO: Use plain wording for checklist items, phrased as what to confirm (Degani and Wiener: wording affects compliance).
- Rule DON'T: Require taps during the call to keep the AI working, and don't animate items in a way that pulls attention from the caregiver. Use calm, subtle transitions.

### Gaps
- No clinical study was found on glanceability metrics (time-to-comprehend) for live-call documentation UIs.
- Specific type-size recommendations from NIST or clinical sources were not retrieved.

## Q6. Review and attestation moments: deliberate but quick confirmation

### Takeaway
Confirmation is effective only when rare and specific. NN/g recommends avoiding routine confirmations, being specific about consequences, and using progressive disclosure for detail. Amershi G16 (convey consequences) and the automation-bias accountability mitigator support a single, summary-first approval step.

### Cited Findings
- NN/g: the most important considerations are not overusing confirmation dialogs and being specific enough that users know what they are agreeing to. Use progressive disclosure ("Tell me more") so users can learn consequences before committing. — [NN/g Confirmation Dialogs](https://www.nngroup.com/articles/confirmation-dialog/)
- Dialog fatigue: users become so used to dismissing dialogs that they stop reading them. — [UX Planet](https://uxplanet.org/confirmation-dialogs-how-to-design-dialogues-without-irritation-7b4cf2599956) (secondary source)
- Amershi G16, "Convey the consequences of user actions." — [MSR project page](https://www.microsoft.com/research/project/guidelines-for-human-ai-interaction/)
- Emphasizing user accountability mitigates automation bias. — [Goddard 2012, PMC3240751](https://pmc.ncbi.nlm.nih.gov/articles/PMC3240751)

### Inferences
- Rule DO: Make the review screen a single summary before commit: patient, caller, date and duration, items Verified / Edited / Not discussed / Needs review, each with its quote. Then one primary button whose label states the consequence: "Save to [Patient]'s chart". Avoid "OK" or "Submit".
- Rule DO: Block approval until "Needs review" items are resolved (accept, edit, or mark not discussed). Make this a deterministic app check, not a model judgment. Show why the button is disabled ("Resolve 2 items to save").
- Rule DON'T: Require a checkbox per item plus an "I attest" checkbox. Per-item resolution already provides the deliberate step; a single attestation sentence above the button is enough.
- Rule DO: After saving, show a success state with what was saved, the time, and an undo or amend path if the chart integration supports it. Record an audit event of who approved, when, and which items were edited.
- Rule DO: For care-manager timeline and transfer-portal reuse, treat "AI-suggested, awaiting human approval" as a first-class, visually distinct state across all three surfaces.

### Gaps
- No empirical clinical study was found that compares attestation designs (single button vs checkbox vs typed confirmation) for AI-drafted documentation.

## Q7. Critiques of consumer-style minimalism in clinical software

### Takeaway
I found no direct critique of "Apple-style" or "flat" design in clinical software. The relevant critique is that over-filtering and fragmentation hide context clinicians need to assemble the picture. Minimalism should mean removing irrelevant content and noise, not hiding decision-relevant data, and flat styling must still keep affordances and status distinguishable.

### Cited Findings
- The UTHealth minimalism guideline endorses showing only needed information but separately addresses display density, so the goal is tuning, not stripping. — [UTHealth SBMI](https://sbmi.uth.edu/nccd/ehrusability/design/guidelines/Principles/minimal.htm)
- Inpatient providers preferred seeing context over having data filtered out. Abstraction with adjustable detail was proposed. — [ACI 2020, PubMed 33086396](https://pubmed.ncbi.nlm.nih.gov/33086396/)
- A scoping review links poorly designed interfaces to task-switching, prolonged navigation, and fragmented critical information. In one study, 72% of information was reviewed more than once in conventional EHRs vs 17% in a user-composable version. — [PMC9422765](https://pmc.ncbi.nlm.nih.gov/articles/PMC9422765) [uncertain: the 72%/17% figure was surfaced via search summary; verify in full text]
- EHR designs tend to fragment information, making it hard to "get the full picture" (oncology). — [White Rose e100281](https://eprints.whiterose.ac.uk/173194/1/e100281.full.pdf)
- Phansalkar's visibility principle requires alert areas to be visually distinguishable through background, border, highlight, or bold. Overly uniform, low-contrast styling conflicts with this. — [PMC4173170](https://pmc.ncbi.nlm.nih.gov/articles/PMC4173170)

### Inferences
- Apple-inspired translation: use calm surfaces, generous spacing, a clear type hierarchy (SF-like system font, a few weights), restrained color, and subtle depth. Keep:
  - (a) explicit text labels on all statuses and actions, not icon-only;
  - (b) visible borders or fills on controls so affordances survive "flat" styling;
  - (c) WCAG AA contrast or better, avoiding the light-gray-on-white text common in consumer UIs;
  - (d) density appropriate to experts on review and timeline screens.
- Rule DON'T: Hide the patient identifier, source quotes, or unresolved counts to achieve a cleaner look. Those are safety-relevant.
- Rule DO: Let calm visuals do the work of de-emphasis (secondary gray text, collapsed history) while safety-relevant items keep strong signals.
- Apple Human Interface Guidelines were not fetched this session, so specific HIG citations (Dynamic Type, SF Symbols, semantic colors) are not sourced here [uncertain].

### Gaps
- No peer-reviewed critique specifically of consumer or "Apple-like" minimalism in EHRs was found.
- No AHRQ PSNet piece was retrieved on this topic this session.
