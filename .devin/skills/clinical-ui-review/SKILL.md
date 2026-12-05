---
name: clinical-ui-review
description: Review the standalone care timeline and hospital-to-SNF portal for clinical usability, accessibility, and desktop and iPad layout. Use for evidence-backed UI audits and prioritized improvement recommendations.
---

# Clinical UI review

Review the running UI. Recommend changes; do not implement them unless requested. Read `DEVIN.md`, `PROJECT.md`, and `app/README.md` first. Use synthetic fixtures only. Do not change clinical thresholds, source data, orders, or placement. Assess usability, not clinical validity or regulatory compliance.

## Run and capture

Work from the repository root. Check that the loopback ports below are free, or substitute unused ports. Do not stop another session's server. Use a new portal store path for each review and a fresh browser profile or isolated context for the standalone timeline.

Use `JUDGE=stub` even if your shell sets `JUDGE=openai`. The stub makes medication intent checks deterministic without a hosted model. The portal runs those checks during intake and stage updates; the standalone timeline displays findings generated before its server starts.

**Portal** (`app/portal/`):

```sh
JUDGE=stub LLM_BASE_URL="" python3 -m app.portal.server --port 8890 --store "out/ui-review-transfers-$(date +%s).json"
```

At `http://127.0.0.1:8890/`, import the simulated Epic packet (SYN-001). Review the discharge profile, compare all three SNF matches, record a choice with an open demo bed, and open that facility's inbox. Open the new transfer, load admission documents and then day 4 documents. Inspect the change summary, bleeding alert, evidence, draft follow-up and checked state. Import the same packet again to check the duplicate notice. If reviewing intake limits, upload the bundled SYN-002 packet and inspect the partial-assessment notice.

**Standalone timeline** (`app/`):

```sh
JUDGE=stub python3 -m med_engine.run data/synthetic/patient_record.json
python3 -m engine.pipeline data/synthetic/patient_record.json --raw-extraction engine/fixtures/SYN-001_raw_extraction.json --medication-findings output/SYN-001.medication.json
JUDGE=stub python3 -m http.server 8891 --bind 127.0.0.1
```

At `http://127.0.0.1:8891/app/`, inspect discharge, admission, and day 4. Open the lisinopril evidence at each stage and the day 4 alert. Compare placement options and try a local review or checklist action. Use a disposable worktree if generating findings would overwrite local work.

Use Chrome at desktop (`1366 × 900` CSS px), iPad portrait (`768 × 1024`), and iPad landscape (`1024 × 768`). Enable touch emulation for iPad. Capture the decision and alert states and any reproduced problem under `out/ui-review/`, with surface, state, and viewport in each filename. Measure viewport and target size in CSS pixels. Trace one key keyboard path on desktop, including focus after actions that redraw the view. Label emulation as emulation; do not claim assistive technology or physical device testing unless performed. Report anything you could not render or exercise.

## Review checklist

Apply these checks to the local workflow. Follow local US demo conventions and do not import regional identifiers, clinical defaults, or regulatory requirements from the reference.

| Check | What to inspect | Reference |
| --- | --- | --- |
| Patient context | Can staff confirm name, demo ID, stage, and receiving facility before acting, including after scrolling or switching roles? Is synthetic status visible? | G1; G3 Patient List View |
| Time and handoff | Is the selected stage distinct from past events? Are date formats, ordering, and changed-since-previous evidence clear? Can staff tell who owns the next step? | G2; G9 |
| Medication readability | Can staff distinguish drug, dose and units, and held, active or overdue states without guessing? Are exact quotes, stop or restart conditions, and missing facts easy to find? | G5 Medication Line and Medications List |
| Decision support | Does an alert state the risk, why it fired, and the next human action at the point of review? Can staff distinguish new, pending, approved, dismissed and draft states without color alone? Does an action acknowledge the result without implying an order or placement changed? | G6 Decision Support |
| Match and transfer | Are availability, fit reasons, limitations and citations easy to compare? Can staff distinguish the recommended facility from the recorded choice and demo bed counts from CMS data? | G3 Patient List View; G6 Decision Support |
| Touch and keyboard | Do content and controls reflow without horizontal overflow, clipping or hover-only access? Check focus order, visible focus, accessible control names, and reachable touch actions. Use the source's 48 CSS px touch target and 56 px primary action as review benchmarks, not a compliance claim. | TouchButton; G9 accessibility |

## Report

Return a prioritized list, not an implementation plan alone. Start with the highest-risk observation. Use **P1** for a risk of acting on the wrong patient, stage or action; **P2** for friction likely to delay or obscure a decision; **P3** for lower-impact polish. For each item include:

1. The surface, role, stage and viewport, with steps to reproduce.
2. The observed behavior and its likely consequence. Link the screenshot and cite a DOM measurement or source location when useful.
3. One specific recommendation, the checklist principle it supports, and how to verify it.

Name the strongest behavior to preserve and note review gaps. Distinguish observed defects from hypotheses. Do not claim that the review certifies the UI.

## Reference and attribution

Adapted as an original review checklist using Gabe Rijpma's [Common User Interface](https://github.com/giussepe198/common-user-interface/tree/e110b278cb7663bc6ffba12c279e2fa1049b84f2), an independent project informed by NHS CUI. The references above point to its [guidance notes](https://github.com/giussepe198/common-user-interface/tree/e110b278cb7663bc6ffba12c279e2fa1049b84f2/nhs-cui-react/docs/guidance-notes) and [TouchButton guidance](https://github.com/giussepe198/common-user-interface/tree/e110b278cb7663bc6ffba12c279e2fa1049b84f2/nhs-cui-react/src/touch/TouchButton). See the upstream [license](https://github.com/giussepe198/common-user-interface/blob/e110b278cb7663bc6ffba12c279e2fa1049b84f2/LICENSE) (Apache-2.0 for the library and its documentation) and [notice](https://github.com/giussepe198/common-user-interface/blob/e110b278cb7663bc6ffba12c279e2fa1049b84f2/NOTICE.md) (source guidance has separate terms, including the Open Government Licence v3.0 where applicable). This skill does not redistribute source documents, code, illustrations, or logos.
