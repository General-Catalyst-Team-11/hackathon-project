# Post-Acute Transitions Risk Engine

Team 11, Health Frontier NYC hackathon (Dec 4 to 5, 2026).

A care manager tool that follows a patient from hospital to skilled nursing facility and checks three risks against each other: medications, monitoring intensity (including communication with the patient and family), and facility fit. See [PROJECT.md](PROJECT.md) for the full context, demo story, data contract and plan.

## Repo layout

| Path | What |
| --- | --- |
| `PROJECT.md` | Project context and build plan |
| `data/cms/` | Real public CMS data for 439 NYC metro nursing homes and 80 home health agencies, with its own README |
| `data/synthetic/` | Synthetic demo patient and answer key, 4 seed patients from the Synthetic Hospital benchmark, synthetic facility capability data |
| `scripts/pull_cms.py`, `scripts/build_readme.py` | Re-pull the CMS data and rebuild its README (Python standard library only) |
| `scripts/pick_demo_facilities.py` | Suggest real facilities for demo Facilities A, B and C |
| `scripts/make_synthetic_capabilities.py` | Regenerate synthetic facility capability data (seeded) |
| `scripts/pull_synthetic_hospital.py` | Re-extract the 4 seed patients from the Synthetic Hospital database |

## Quick start

```
python3 scripts/pick_demo_facilities.py --role A --county Kings
python3 scripts/pick_demo_facilities.py --role BC --near <planned facility CCN>
python3 scripts/pull_cms.py && python3 scripts/build_readme.py   # refresh CMS data
```

## Prepared before the event

The event rules ask teams to be transparent about what existed before the hackathon. Prepared before kickoff on Dec 4, 2026:

- The project concept and plan (`PROJECT.md`).
- Public CMS data pulls and the scripts that produce them (`data/cms/`, `scripts/pull_cms.py`, `scripts/build_readme.py`, `scripts/pick_demo_facilities.py`).
- One synthetic demo patient and its planted answer key; 4 seed patients extracted from the Synthetic Hospital benchmark with our synthetic overlays; synthetic facility capability data (`data/synthetic/`, and the two scripts above).

Everything else (the risk engines, AI extraction and explanation, the app, the audio briefing, the additional test patients and the evaluation) is built during the event.

## Data and privacy

- **No real patient data.** All patient data is synthetic and labeled as such. Seed patients come from [Synthetic Hospital](https://github.com/sparkcpark/synthetic_hospital) (MIT, Copyright (c) 2026 sparkcpark; Park, Chen, Dettmers 2026).
- **Facility capability data is synthetic, for demonstration.** Languages, specialty services, payers and open beds are not in public data; we manufactured them and label them synthetic on screen.
- **Facility data is real and public** (CMS Provider Data Catalog). Facility names are real and shown in the demo, always with CMS cited as the source and the measurement period. We present what CMS reports, not our own verdict on a facility.
- Thresholds for tiers and facility flags are team-set demo values, not clinical standards.
