# Hippocratic AI competitor profile (as of 2026-12-05)

Reading notes for the report writer:
- Almost every performance, safety, and volume number below is company-reported. I found no independent audit or peer-reviewed external evaluation.
- Business Wire and Fierce Healthcare pages returned HTTP 403 to direct fetch. Facts attributed to them come from search-result extracts of those pages, not a full read. They are marked "(via search extract)".
- Interaction counts rise quickly across sources (1.85M calls in Mar 2025, 115M+ by late 2025, 180M+ in Apr 2026, 323M+ in Nov 2026). The company uses "calls", "interactions", and "conversations" loosely, so the series is not strictly comparable.

## 1. Products: what Hippocratic AI sells

### Takeaway
Hippocratic AI sells voice-first generative AI agents that phone patients (and now answer inbound calls) for non-diagnostic tasks, powered by its proprietary Polaris "constellation" of LLMs, now at Polaris 6 Ultra (Nov 2026). In 2026 it expanded from outbound patient calls into an inbound "AI Front Door", an inpatient "Nurse Co-Pilot", and life sciences (Grove AI acquisition). I found no product aimed at skilled nursing facilities, facility selection, or cross-setting medication reconciliation.

### Cited Findings

Polaris versions
- Polaris 1.0: original "safety-focused LLM constellation" paper posted to arXiv March 2024 (arXiv:2403.13313) — [arXiv](https://arxiv.org/html/2403.13313v1)
- Polaris 3.0: announced 19 Mar 2025; described as a 4.2-trillion-parameter suite of 22 LLMs, built on feedback from 1.85 million patient calls handled by Polaris 1.0 and 2.0 — [Business Wire, 2025-03-19](https://www.businesswire.com/news/home/20250319172281/en/Hippocratic-AI-Releases-Polaris-3.0-A-4.2-Trillion-Parameter-Suite-of-22-LLMs-Enhancing-Patient-Safety-and-Experience-By-Leveraging-Real-World-Experiences) (via search extract)
- Polaris 4: described in arXiv:2603.29893 as one core conversation model (300B parameters, distilled from a 405B teacher) plus 30+ supervisor models and online/offline verifiers — [arXiv 2603.29893](https://arxiv.org/html/2603.29893v1)
- Polaris 5.0: launched 30 Apr 2026, "built on 180M+ real patient interactions and benchmarked against every major frontier model" — [hippocraticai.com, 2026-04-30](https://hippocraticai.com/hippocratic-ai-launches-polaris-5-0-the-first-evidence-based-ai-for-healthcare-proven-to-outperform-major-frontier-models/). Secondary coverage reports a 700B-parameter core model in a 5-trillion-parameter constellation, 20+ new clinical skills (drug safety, lab interpretation, clinical escalation, insurance benefits, medical intake, empathetic conversation), and "acoustic biomarkers" such as cough detection — [Healthcare Technology Report](https://thehealthcaretechnologyreport.com/hippocratic-ai-launches-polaris-5-0-to-outperform-major-frontier-models-on-medical-safety/) (via search extract) [uncertain: not read in full]
- Polaris 6 Ultra (also written "Polaris 6.0"): announced 2 Nov 2026; 7.4-trillion-parameter constellation around a 671B primary model, 30 specialist supervisor models, 142 continuous production monitors, trained on 323M+ patient conversations; features include "bedside intuition" (278 ms time-to-first-sentence), a clinician-facing Safety Portal that logs planning decisions against transcripts, Care Voice v3, and Clinical ASR v3 "conditioned on the patient's longitudinal EHR chart and dialogue history" — [HIT Consultant, 2026-11-02](https://hitconsultant.net/2026/11/02/hippocratic-ai-unveils-polaris-6-ultra-bedside-intuition-healthcare-model/)

Agents and use cases
- Company agent catalog claims "1000+ AI Healthcare Agents", grouped by goal: Quality Improvement (annual wellness visit outreach, flu vaccination, colorectal screening), Care Management, Readmission Prevention (pneumonia post-discharge recovery support), Rapid Response (flood preparedness outreach), Patient Intake History, Inbound Appointment Scheduling, CMS TEAM (lower extremity joint replacement discharge call), RWE/ePRO follow-up, Patient Assistance Program outreach, MedInfo call center (adverse event detection), clinical trial coordinator support. Page viewed Dec 2026 — [hippocraticai.com/view-all-agents](https://www.hippocraticai.com/view-all-agents)
- The same catalog does not mention skilled nursing, post-acute, transitions of care, facility placement, or home health. "Medication reconciliation" is not named; the nearest items are "Conduct medication review" inside the joint replacement discharge call and "Collect patient's med list" in intake — [hippocraticai.com/view-all-agents](https://www.hippocraticai.com/view-all-agents)
- Earlier (Jan 2025) the company listed agent roles including pre-operative, chronic care management, post-discharge, assisted living, clinical trial coordination, patient education, "transitions of care check-in", and wellness coaching; payer skills included eligibility and benefits confirmation, medication reconciliation, case management, and annual health risk assessments — [Fierce Healthcare, Jan 2025](https://www.fiercehealthcare.com/ai-and-machine-learning/hippocratic-ai-banks-141m-series-b-hits-unicorn-status-it-rolls-out-ai) (via search extract)
- Third-party summary (undated, likely 2025): 300+ pre-built agents across 25 specialties plus a no-code Agent Trainer; voice and text in 20+ languages — [Sacra](https://sacra.com/c/hippocratic-ai/) [uncertain: aggregator; language count conflicts with the Polaris 4 paper, see section 6]

App store and clinician-built agents
- Healthcare AI Agent App Store launched January 2025; licensed clinicians build and deploy agents and receive revenue share — [Contrary Research](https://research.contrary.com/company/hippocratic-ai); [Fierce Healthcare, Jan 2025](https://www.fiercehealthcare.com/ai-and-machine-learning/hippocratic-ai-banks-141m-series-b-hits-unicorn-status-it-rolls-out-ai) (via search extract)
- Current product navigation lists: AI Front Door, Nurse Co-Pilot, AI Anti-abrasion, AI Physician Front Door, AI Compliance Supervisor, AI Certified Agent Builder, plus provider, payor, life sciences, and med tech lines (names only, viewed Dec 2026) — [hippocraticai.com](https://hippocraticai.com/hippocratic-ai-launches-polaris-5-0-the-first-evidence-based-ai-for-healthcare-proven-to-outperform-major-frontier-models/)

2026 launches and acquisitions
- Grove AI acquisition completed, announced 12-13 Jan 2026; adds clinical trial engagement (the "Grace" multilingual agent and a participant relationship management platform) — [Business Wire, 2026-01-13](https://www.businesswire.com/news/home/20260113404488/en/Hippocratic-AI-Expands-Across-Healthcare-Verticals-Following-Rapid-Adoption-of-Generative-AI-Healthcare-Agents) (via search extract); [Contrary Research](https://research.contrary.com/company/hippocratic-ai)
- 16 Apr 2026: launched AI Front Door (inbound patient access: scheduling, lab results, billing, care follow-ups in one continuous conversation across channels; positioned as replacing call centers and digital front doors) and Nurse Co-Pilot (voice assistant for inpatient nurses) — [Business Wire, 2026-04-16](https://www.businesswire.com/news/home/20260416138680/en/) (via search extract); [HIT Consultant, 2026-04-17](https://hitconsultant.net/2026/04/17/hippocratic-ai-front-door-nurse-co-pilot-voice-automation/) (via search extract)
- Nurse Co-Pilot launch workflows: admission education, patient education, caregiver engagement, medication adherence. A nurse launches it from the EHR, selects patient and workflow, and the AI phones the patient; no app. Co-developed with Cleveland Clinic, OhioHealth, and Cincinnati Children's. Company claims 1 to 4 hours returned per nurse per shift — [Becker's](https://www.beckershospitalreview.com/healthcare-information-technology/agentic-ai-arrives-for-nursing-shifts-and-health-system-call-centers/) (via search extract); [Fierce Healthcare, Apr 2026](https://www.fiercehealthcare.com/ai-and-machine-learning/hippocratic-ai-rolls-out-2-new-tools-aimed-expanding-clinical-access) (via search extract)
- "Agentic orchestrators" to coordinate teams of voice agents were also rolled out (date not confirmed; page not readable) — [Fierce Healthcare](https://www.fiercehealthcare.com/ai-and-machine-learning/hippocratic-ai-rolls-out-agentic-orchestrators-coordinate-voice-ai-teams) [uncertain: headline only]
- 19 Oct 2026: appointed seven senior executives across operations, legal, government solutions, pharma, global partnerships, marketing — search extract of a company release [uncertain: primary release not opened; no stable URL captured]

### Inferences
- The product center of gravity is agent-to-patient conversation at scale. Even the "nurse" product (Co-Pilot) works by having the AI phone the patient on the nurse's behalf; it is not a documentation or chart-review tool.
- 2026 direction is horizontal expansion (inbound access, pharma, payers, government), not deeper into post-acute facility workflows.

### Gaps
- No evidence of any clinical documentation or ambient scribe product. Contrary describes an earlier "Hippocratic Co-Pilot" touching "documentation", but CEO Shah is quoted there calling EMR documentation "too low a bar".
- "AI Anti-abrasion", "AI Physician Front Door", and "AI Compliance Supervisor" appear in site navigation but I did not find descriptions.
- No SNF, facility selection, or post-acute placement product found. Absence of evidence in public sources; a private pilot cannot be ruled out.

## 2. How it frames its scope (non-diagnostic, patient-facing; chart reading; cross-setting work)

### Takeaway
Hippocratic AI explicitly scopes itself to patient outreach, intake, navigation, and support, and says it does not diagnose or prescribe. Its unit of work is a conversation with a patient, grounded in scripts, policies, and scheduler APIs. Chart data enters as context for the call (and for speech recognition), not as an object the product audits, reconciles, or cites back to a clinician.

### Cited Findings
- Stated exclusions on the company "why" page (viewed Dec 2026): agents do not diagnose conditions, do not prescribe medications, and do not handle hospice care, mental health disorders, or children under two. Focus: "patient outreach, intake, care navigation, and support, with clinical judgment escalated to licensed humans" — [hippocraticai.com/why-hippocratic-ai](https://hippocraticai.com/why-hippocratic-ai/)
- CEO Munjal Shah has said the company would not diagnose and considered EMR admin tasks like documentation "too low a bar" for impact; agents handle non-diagnostic tasks such as intake, scheduling, chronic-care follow-up — [Contrary Research](https://research.contrary.com/company/hippocratic-ai)
- The Polaris 4 paper describes the system reading conversation transcripts, querying a scheduler API, and doing retrieval over payer/provider policy documents, FAQs, manuals, policy PDFs, and IVR scripts. Its multi-call memory is described as carrying "non-EHR" information in a HIPAA-compliant database. Form Fill populates a form template from the call transcript — [arXiv 2603.29893](https://arxiv.org/html/2603.29893v1)
- Hallucination controls in that paper concern scheduling facts and "policy quoting" (0.01% policy-quoting hallucination rate offline); verification is of the agent's own utterances against policy/scheduler data — [arXiv 2603.29893](https://arxiv.org/html/2603.29893v1)
- Polaris 6 Ultra's speech recognition is "conditioned on the patient's longitudinal EHR chart and dialogue history". This is the only EHR-reading capability described in the launch coverage; no document handling or medication reconciliation is mentioned — [HIT Consultant, 2026-11-02](https://hitconsultant.net/2026/11/02/hippocratic-ai-unveils-polaris-6-ultra-bedside-intuition-healthcare-model/)
- EMR integrations reported: Epic, Cerner, Salesforce, athenahealth, eClinicalWorks, NextGen — [Contrary Research](https://research.contrary.com/company/hippocratic-ai) [uncertain: secondary source; the company "why" page itself makes no specific EHR integration statement]
- Medication-related supervisors cover medication identification and stoppage, overdose, and condition-specific disallowed OTC products, within a patient conversation — [arXiv 2603.29893](https://arxiv.org/html/2603.29893v1)

### Inferences
- "Medication reconciliation" in Hippocratic's vocabulary appears to mean asking the patient what they take and reviewing a list verbally (intake "collect patient's med list", discharge call "medication review"). I found no description of a document-to-document comparison of medication lists across care settings (hospital discharge summary vs SNF MAR vs home list).
- Outputs are call transcripts, filled forms, and escalations. I found no claim of source-linked citations to chart documents for a clinician reviewer.
- Every described workflow is agent-to-patient (or agent-to-caregiver). None is facility-to-facility.

### Gaps
- The phrase "non-diagnostic, patient-facing" is widely attributed to the company in press, but I could not capture a dated primary-source quote with that exact wording; the "why" page statement above is the closest primary evidence.
- Depth of EHR read/write in production (what fields, whether discharge summaries are parsed) is not publicly specified.

## 3. Safety claims and evidence

### Takeaway
The safety case is "output testing": thousands of licensed clinicians place simulated calls and grade them, plus a real-time supervisor-model constellation and live escalation to human nurses. Numbers are large and steadily growing (8,000+ clinicians, 725K+ test calls, 99.9% "clinical safety score"), but all are self-reported, published as company preprints, and one 2026 headline claim had to be softened.

### Cited Findings
- Polaris 3.0 RWE-LLM evaluation (2025): 6,234 US licensed clinicians (5,969 nurses, 265 physicians) evaluated 307,038 unique calls. "Correct medical advice" rates: ~80% pre-Polaris, 96.79% (1.0), 98.75% (2.0), 99.38% (3.0) — [hippocraticai.com RWE-LLM](https://hippocraticai.com/real-world-evaluation-llm/); [hippocraticai.com post](https://hippocraticai.com/?p=2335) (via search extract)
- Polaris 3.0 release also reported 98.5% health risk assessment documentation accuracy, AI-refusal rate 2.68% (down from 6.06% on 2.0), call completion 96.46% — [Business Wire, 2025-03-19](https://businesswire.com/news/home/20250319172281/en) (via search extract)
- Polaris 4 paper (arXiv:2603.29893, Hippocratic-authored, 28 authors, corresponding author Subhabrata Mukherjee): 7K+ licensed clinicians, 500K+ test calls, 115M+ live interactions; clinical safety score 99.9%; average patient rating 8.95. Reported error rates vs GPT-4o baseline: labs/vitals 0.01% vs 18.0%; medications 0.01% vs 10.9%; human escalation 0.07% vs 15.0%; appointment booking 0.1% vs 23.1%; form fill 0.5% vs 64.6%; clarification/recovery 2.0% vs 24.6%. Scheduling hallucination 0.49% without and 0.13% with online verifier — [arXiv 2603.29893](https://arxiv.org/html/2603.29893v1)
- Acknowledged weaknesses in the same paper: some hallucinations pass the online verifier and are caught only offline; 60% of form-fill errors trace to upstream ASR/orchestration; generic Arabic ASR can exceed 30% word error rate on medication names; IVR navigation error rate stays at 18.0% — [arXiv 2603.29893](https://arxiv.org/html/2603.29893v1)
- Current (Dec 2026) site claims: 8,000+ US licensed clinicians made 725K+ test calls, grading each response as correct, wrong-but-no-harm, minor, severe, or fatal; real-world performance "cross-validated against 323M+ live interactions"; compliance listed as HIPAA, HITRUST, SOC 2 — [hippocraticai.com/why-hippocratic-ai](https://hippocraticai.com/why-hippocratic-ai/)
- Escalation design: agents hand off live, mid-call, to a human nurse "the moment a call needs one"; "escalation decisioner" supervisors gate high-risk cases (paper example: fall with head strike plus mental health concern routed to a live team member rather than booked routinely) — [hippocraticai.com/why-hippocratic-ai](https://hippocraticai.com/why-hippocratic-ai/); [arXiv 2603.29893](https://arxiv.org/html/2603.29893v1)
- RWE-LLM review tiers: flagged interactions get internal nurse review, then physician adjudication when needed — [hippocraticai.com RWE-LLM](https://hippocraticai.com/real-world-evaluation-llm/) (via search extract)
- Polaris 5.0 benchmark claim (Apr 2026): 99.95% on drug safety tasks vs 87.9% for the closest competitor (GPT 5.4 Mini), company-run. Initial marketing said it outperformed "every" frontier model; this was corrected to "major" frontier models — [Complete AI Training](https://completeaitraining.com/news/hippocratic-ai-corrects-claim-that-polaris-50-outperforms/) (via search extract) [uncertain: low-authority secondary source; the live headline does read "Major Frontier Models", consistent with a revision — [hippocraticai.com](https://hippocraticai.com/hippocratic-ai-launches-polaris-5-0-the-first-evidence-based-ai-for-healthcare-proven-to-outperform-major-frontier-models/)]
- Polaris 6 Ultra ASR claims (Nov 2026): misheard medications or symptoms down from 1.19 to 0.20 per 100 calls; hallucinated words on noise-only audio down from 24% to 0.6%; background TV misattributed to patient down from 64.8% to under 3%; validation cohort of 2,778 clinician-reviewed production calls — [HIT Consultant, 2026-11-02](https://hitconsultant.net/2026/11/02/hippocratic-ai-unveils-polaris-6-ultra-bedside-intuition-healthcare-model/)
- Shah describes the approach as "bottoms-up regulation", relying on practicing clinicians as safety evaluators, with a five-step internal safety certification — [Contrary Research](https://research.contrary.com/company/hippocratic-ai)

### Inferences
- The safety model is probabilistic and statistical: grade many outputs, add supervisor models, monitor in production. It is not a deterministic, clinician-approved rule layer whose behavior can be inspected rule by rule. A competitor can position "deterministic checks plus source citation per fact" against "99.x% graded-call accuracy".
- The Polaris 6 baseline figures are themselves revealing: prior-generation production audio apparently misattributed background TV to the patient in 64.8% of a test condition and hallucinated words on noise 24% of the time. Voice is an inherently lossy input channel for clinical facts.
- A residual medication mishearing rate of 0.20 per 100 calls, at hundreds of millions of interactions, is a non-trivial absolute number of events (my arithmetic, not a company figure).

### Gaps
- No independent, peer-reviewed evaluation of Hippocratic's safety claims found (searched Dec 2026). arXiv/company preprints only.
- arXiv 2603.29893 dating is inconsistent: the ID implies March 2026, while the fetched page showed a 9 Feb 2026 stamp and an "August 24, 2026" manuscript header. Treat as "2026 preprint" [uncertain].
- No public count of severe/fatal-graded outputs, and no published adverse event data from live deployments.

## 4. Customers, deployments, and reported outcomes

### Takeaway
Customers are large health systems first, then payers and pharma; several health systems are also investors. Volume claims reached 323M+ interactions by Nov 2026. Publicly reported outcomes are mostly satisfaction and accuracy metrics; I found no published readmission or hard clinical outcome numbers, and no named SNF or post-acute operator customer.

### Cited Findings
- Named health systems across sources: WellSpan Health (launched Sep 2024), OhioHealth (16 hospitals, Medicare Annual Wellness Visit pilot), Cleveland Clinic, Cincinnati Children's, Universal Health Services, Northwestern Medicine, Ochsner Health, Moffitt Cancer Center, University Hospitals, UNC Health, Memorial Hermann (investor), Sheba Medical Center; international: Burjeel (UAE), Eucalia (Japan) — [Contrary Research](https://research.contrary.com/company/hippocratic-ai); [Sacra](https://sacra.com/c/hippocratic-ai/); [Business Wire, 2026-01-13](https://www.businesswire.com/news/home/20260113404488/en/Hippocratic-AI-Expands-Across-Healthcare-Verticals-Following-Rapid-Adoption-of-Generative-AI-Healthcare-Agents) (via search extract) [uncertain for Northwestern, Ochsner, Moffitt, University Hospitals: from a search summary of aggregator pages]
- Homeward Health partnership (rural and underserved communities), Jan 2026 — [Business Wire, 2026-01-13](https://www.businesswire.com/news/home/20260113404488/en/) (via search extract)
- AI Front Door initial partners include WellSpan and Cincinnati Children's (Apr 2026); Becker's reported rollout to initial partners in May 2026 — [Business Wire, 2026-04-16](https://www.businesswire.com/news/home/20260416138680/en/) (via search extract); [Becker's](https://www.beckershospitalreview.com/healthcare-information-technology/agentic-ai-arrives-for-nursing-shifts-and-health-system-call-centers/) (via search extract)
- Partner counts: 23 health systems, payors, and pharma partners by Dec 2024; 50+ healthcare partners by Nov 2025 — [Contrary Research](https://research.contrary.com/company/hippocratic-ai)
- One profile claims 60+ enterprise clients including 40+ health systems, five of the largest US payers, and seven of the top-20 biopharma companies — search extract of aggregator profiles such as [Enterprise DNA](https://enterprisedna.co/resources/ai-map/company/hippocratic-ai) [uncertain: unverified secondary]
- Volume timeline: "hundreds of thousands" of patient calls (Jan-Feb 2025, Series B release); 1.85M calls (Mar 2025); 115M+ interactions (cited Oct 2025 to Feb 2026); 180M+ (Apr 2026); 323M+ (Nov-Dec 2026) — [Business Wire, 2025-01-09](https://www.businesswire.com/news/home/20250109643850/en/Hippocratic-AI-Completes-141MM-Series-B-Financing-Round-Led-by-Kleiner-Perkins-Valuing-the-Company-at-1.64B) (via search extract); [Contrary Research](https://research.contrary.com/company/hippocratic-ai); [hippocraticai.com](https://hippocraticai.com/hippocratic-ai-launches-polaris-5-0-the-first-evidence-based-ai-for-healthcare-proven-to-outperform-major-frontier-models/); [hippocraticai.com/why-hippocratic-ai](https://hippocraticai.com/why-hippocratic-ai/)
- Reported outcomes: patient rating 8.7/10 (Dec 2024) and 8.95 (Polaris 4 paper); patient comfort up from 88.9% to 94.6% between Polaris 1.0 and 3.0; average call duration up from 5.5 to 9.5 minutes; OhioHealth pilot matched human staff accuracy on pre-visit questionnaires and reduced charting time (no figures) — [Contrary Research](https://research.contrary.com/company/hippocratic-ai); [arXiv 2603.29893](https://arxiv.org/html/2603.29893v1)
- Company site claims "12x average ROI across use cases" and lists readmission reduction, chronic-care capacity, and Spanish-speaking engagement metrics, but the values rendered as blank placeholders ("0 %") in the fetched text — [hippocraticai.com/why-hippocratic-ai](https://hippocraticai.com/why-hippocratic-ai/)
- 24 Apr 2026 release titled "Hippocratic AI Expands Footprint, Partners with Leading Health Systems to Improve Patient Outcomes" exists; body not readable — [Business Wire, 2026-04-24](https://www.businesswire.com/news/home/20260424198480/en/) [uncertain: headline only]

### Inferences
- Buyers are hospital/health system population health, access, and nursing leaders, payer care management and Stars/quality teams, and pharma patient support/clinical trial teams. The post-acute operator (SNF, home health agency) is not a visible buyer.
- The CMS TEAM joint replacement discharge call shows the company pursuing hospital-side episode accountability, which overlaps with post-acute transitions from the hospital's perspective, but through patient phone calls rather than facility coordination.

### Gaps
- No published readmission-reduction figures with methodology found.
- No named SNF, home health, or post-acute network customer found in trade or company sources (searched Dec 2026).
- Revenue/ARR not found in accessible sources.

## 5. Business: pricing, funding, investors, headcount, partnerships

### Takeaway
About $404M raised, last priced at $3.5B (Series C, Nov 2025); General Catalyst is confirmed as a seed co-lead and repeat investor, and the company idea reportedly originated with GC's Hemant Taneja. Pricing was promoted at $9 per agent-hour, billed on active time; I could not confirm that this is still the current price in late 2026.

### Cited Findings
- Founded 2023, Palo Alto; CEO Munjal Shah; other leaders include Vishal Parikh (CPO), Meenesh Bhimani (CMO), Subho Mukherjee (Chief Science Officer), Saad Godil (CTO); CBO Dr. Shubhra Jain named in Oct 2026 interview coverage — [Contrary Research](https://research.contrary.com/company/hippocratic-ai); [Dealroom listing of theCUBE talk](https://dealroom.co/news/talk-qos7xYAI99M-hippocratic-ais-31-model-safety-constellation-powers-patient-facing-voic/) (via search extract)
- Rounds: Seed $50M, May 2023 (a16z, General Catalyst); Series A $53M, Mar 2024, $500M valuation (Premji Invest, General Catalyst; SV Angel, Memorial Hermann); $17M extension, Sep 2024 (NVIDIA's venture arm); Series B $141M, Jan 2025, $1.64B valuation (Kleiner Perkins lead; a16z, General Catalyst, NVentures, Premji, SV Angel); Series C $126M, 3 Nov 2025, $3.5B valuation (Avenir Growth lead; CapitalG, General Catalyst, a16z, Kleiner Perkins, Premji, UHS, Cincinnati Children's, WellSpan) — [Contrary Research](https://research.contrary.com/company/hippocratic-ai); [Sacra](https://sacra.com/c/hippocratic-ai/); [Business Wire, 2025-11-03](https://businesswire.com/news/home/20251103432446/en/) (via search extract)
- Total funding $404M after Series C (Contrary shows $402M) — [Sacra](https://sacra.com/c/hippocratic-ai/); [hippocraticai.com/why-hippocratic-ai](https://hippocraticai.com/why-hippocratic-ai/)
- Series C proceeds were earmarked partly for M&A — [MobiHealthNews](https://www.mobihealthnews.com/news/hippocratic-ai-raises-126m-fund-mergers-and-acquisitions) (via search extract)
- No new priced round found in 2026. TipRanks lists an estimated $4B valuation — [TipRanks](https://www.tipranks.com/private-companies/hippocratic-ai) [uncertain: aggregator estimate, not a company announcement]
- General Catalyst: company idea came from a conversation between Shah and GC's Hemant Taneja — [Contrary Research](https://research.contrary.com/company/hippocratic-ai)
- Pricing: $9 per agent-hour, billed only for active time on patient interactions, no upfront license or seat fees; pilots typically start at 25 to 100 agents — [Sacra](https://sacra.com/c/hippocratic-ai/). The $9/hour figure originated in the March 2024 NVIDIA partnership announcement — [National Nurses United](https://www.nationalnursesunited.org/article/risky-business)
- Headcount: 269 (as listed 19 Feb 2026) — [Contrary Research](https://research.contrary.com/company/hippocratic-ai)
- Partnerships: NVIDIA (Mar 2024, low-latency "empathy inference"; NVIDIA publishes a customer story) — [NVIDIA](https://www.nvidia.com/en-us/customer-stories/hippocratic-ai/); Boston Consulting Group (life sciences) and CMS Health Tech Ecosystem (2025) — [Contrary Research](https://research.contrary.com/company/hippocratic-ai); KPMG for international distribution across 40+ countries (undated) — [Sacra](https://sacra.com/c/hippocratic-ai/)
- Available on AWS Marketplace — [AWS Marketplace](https://aws.amazon.com/marketplace/reviews/reviews-list/prodview-gok3uoklc2efo)

### Inferences
- Health systems that are also investors (UHS, WellSpan, Cincinnati Children's, Memorial Hermann) double as reference customers, which strengthens distribution but weakens the independence of customer testimonials.
- Per-active-hour pricing ties Hippocratic's revenue to talk time. A product priced per transition, per verified packet, or per facility would be measured on a different axis.

### Gaps
- Current list price in late 2026 not confirmed; $9/hour is from 2024-2025 sources.
- Revenue, ARR, and burn not found. Headcount after Feb 2026 not found.

## 6. Criticisms and limits

### Takeaway
The loudest criticism is labor: National Nurses United and others attacked the "$9/hour AI nurse" framing as a plan to deskill and replace nurses. Substantive limits are the lack of independent validation, self-run benchmarks (one headline claim walked back), a voice-only channel with measurable transcription error, narrow verified language coverage, and no visible FDA clearance.

### Cited Findings
- NNU cites the March 2024 NVIDIA/Hippocratic announcement of generative AI "nurses" at $9/hour as evidence of intent to replace nurses — [National Nurses United, "Risky Business"](https://www.nationalnursesunited.org/article/risky-business)
- AP (Mar 2025): Hippocratic "caused an uproar" when ads claimed its $9/hour AI nursing assistant could perform as well as a registered nurse; BLS puts RN pay at about $40/hour. NNU's Michelle Mahon: "Hospitals have long been waiting for a tool that seems credible enough to replace nurses"; "The entire system is being shaped to automate, deskill, and eventually replace caregivers." NNU helped organize 20+ hospital demonstrations — [AP via Inc.](https://www.inc.com/associated-press/ai-nurses-are-making-inroads-into-healthcare-humans-have-mixed-feelings/91162202); [AP via Euronews, 2025-03-18](https://www.euronews.com/health/2025/03/18/as-ai-reshapes-patient-care-human-nurses-are-pushing-back-against-its-creeping-influence)
- 2026 coverage of nurse union activism against hospital AI, including strike signs reading "Pay me like one of your AI robots" — [Tech Policy Press](https://techpolicy.press/the-nurses-union-breaking-ranks-to-fight-ai-in-hospitals) (via search extract)
- Analysts list risks: regulatory and malpractice liability for AI errors in patient interactions, labor pushback, commoditization by general-purpose LLMs, founder track record (Shah's prior company Health IQ filed for bankruptcy in 2023), and that benchmark claims are company-reported — [Sacra](https://sacra.com/c/hippocratic-ai/); [Contrary Research](https://research.contrary.com/company/hippocratic-ai)
- Polaris 5.0 "outperforms every frontier model" claim was revised to "major" frontier models (Apr-May 2026) — [Complete AI Training](https://completeaitraining.com/news/hippocratic-ai-corrects-claim-that-polaris-50-outperforms/) (via search extract) [uncertain: low-authority source]
- Language coverage: the Polaris 4 paper documents English, Spanish, and Arabic (Hejazi, Khaleeji, MSA) with mid-call switching, and reports generic Arabic ASR above 30% WER on medication names; Sacra says "20+ languages" — [arXiv 2603.29893](https://arxiv.org/html/2603.29893v1); [Sacra](https://sacra.com/c/hippocratic-ai/) (sources conflict; the paper is the stronger evidence)
- Voice reliance: the company's own Polaris 6 data shows prior-generation issues with misheard medications (1.19 per 100 calls), noise hallucination (24%), and background TV attribution (64.8%), improved but not eliminated — [HIT Consultant, 2026-11-02](https://hitconsultant.net/2026/11/02/hippocratic-ai-unveils-polaris-6-ultra-bedside-intuition-healthcare-model/)
- Broader expert context (not Hippocratic-specific): MIT Technology Review (30 Mar 2026) reports experts want AI health tools evaluated more rigorously by independent parties before wide release — [MIT Technology Review](https://www.technologyreview.com/2026/03/30/1134795/there-are-more-ai-health-tools-than-ever-but-how-well-do-they-work/amp/) (via search extract)

### Inferences
- Regulatory posture appears to be avoidance of device classification by staying "non-diagnostic" and relying on self-certification ("bottoms-up regulation"). This is an inference from scope statements and the absence of any clearance announcement.
- The exclusions (hospice, mental health disorders, under-twos) and the patient-conversation model mean the product is weakest exactly where post-acute patients are hardest: cognitively impaired, hard-of-hearing, or non-verbal SNF residents who cannot be the source of truth on a phone call.

### Gaps
- FDA status: I found no source stating Hippocratic AI holds or has sought FDA clearance, and none stating FDA has acted against it. Treat "not FDA-cleared" as [uncertain: absence of evidence].
- No STAT, Bloomberg, or Modern Healthcare investigative piece specific to Hippocratic's safety was retrieved in this pass (paywalls and time limit); such coverage may exist.
- No documented patient-harm incident found.

## 7. Gaps a transitions-of-care product can position against

### Takeaway
Hippocratic AI automates conversations with patients; it does not, in any public material I found, verify clinical facts against source documents, reconcile records between sending and receiving facilities, enforce deterministic clinician-approved rules, or help match a patient to a facility. Those are open positions, though the claim is based on absence of public evidence rather than an explicit company statement.

### Cited Findings
- Agent catalog (Dec 2026) contains no skilled nursing, post-acute, transitions-of-care, facility placement, or home health entries; discharge-related agents are patient calls (pneumonia post-discharge recovery, joint replacement discharge call) — [hippocraticai.com/view-all-agents](https://www.hippocraticai.com/view-all-agents)
- Medication work is conversational: "Conduct medication review", "Collect patient's med list", medication adherence walkthroughs in Nurse Co-Pilot and Front Door — [hippocraticai.com/view-all-agents](https://www.hippocraticai.com/view-all-agents); [HIT Consultant, 2026-04-17](https://hitconsultant.net/2026/04/17/hippocratic-ai-front-door-nurse-co-pilot-voice-automation/) (via search extract)
- Verification in the published architecture targets the agent's own speech (scheduling facts, policy quoting), using retrieval over policy documents and scheduler APIs; cross-call memory is described as "non-EHR" — [arXiv 2603.29893](https://arxiv.org/html/2603.29893v1)
- Safety is established statistically by clinician-graded test calls and supervisor models, with human involvement via live mid-call escalation to a nurse — [hippocraticai.com/why-hippocratic-ai](https://hippocraticai.com/why-hippocratic-ai/)
- The Polaris 6 Safety Portal logs the model's planning decisions against call transcripts for clinicians — [HIT Consultant, 2026-11-02](https://hitconsultant.net/2026/11/02/hippocratic-ai-unveils-polaris-6-ultra-bedside-intuition-healthcare-model/)
- Exclusions: no diagnosis, no prescribing, no hospice, no mental health disorders, no children under two — [hippocraticai.com/why-hippocratic-ai](https://hippocraticai.com/why-hippocratic-ai/)
- Sacra frames home health triage and pharmacy counseling as possible future adjacencies, not current deployments — [Sacra](https://sacra.com/c/hippocratic-ai/)

### Inferences
Positioning contrasts (each is my inference from the findings above):
- Source verification: Hippocratic traces what the agent said to a transcript and policy. It does not present a clinician with each transition fact (diagnosis, medication, dose, pending lab) linked to the originating document. A product that cites the source page for every fact occupies unclaimed ground.
- Cross-setting medication comparison: no evidence of structured diffing of the hospital discharge list against the SNF admission orders or pre-admission home list. Hippocratic asks the patient; patients in post-acute transitions are often unreliable historians.
- Facility-to-facility accountability: every workflow has the patient as counterpart. There is no described handoff object with named sender, receiver, acknowledgment, and open-item tracking between hospital and SNF or home health.
- Deterministic rules: behavior is governed by LLM supervisors and measured by error rates. There is no described layer of explicit, clinician-authored, versioned rules that always fire the same way and can be audited rule by rule.
- Human review placement: humans are reached by exception (escalation) during a call. A product where a clinician reviews and signs off before anything is sent is a different control model, and fits consequential cross-facility actions better.
- Facility fit/selection: nothing found on matching patient needs to SNF capabilities, bed availability, or acceptance criteria.
- Channel: voice-first, phone-based. Document- and workflow-based tools avoid ASR error on medication names and do not depend on patient cognition, hearing, or language coverage.
- Buyer: Hippocratic sells to health systems, payers, and pharma at enterprise scale (investor-customers, 25 to 100 agent pilots). Post-acute operators and hospital case management/discharge planning teams are not visibly served.
- Complement rather than pure competitor: a post-discharge Hippocratic call happens after the handoff. A product that makes the handoff itself correct could feed, rather than fight, those calls.

### Gaps
- All "does not do" statements are based on public materials as of Dec 2026. Hippocratic's 1,000+ agent catalog was only partially visible (12 listings rendered), so an unlisted transitions or SNF agent could exist. The earlier (Jan 2025) role list did include a "transitions of care check-in" and "assisted living" agent; I found no detail on either.
- Hippocratic's stated M&A budget and rapid vertical expansion mean it could enter post-acute coordination by acquisition; no such deal found as of 2026-12-05.
- Whether Nurse Co-Pilot's "discharge prep" (mentioned in one search summary) includes any written handoff artifact is unknown.
