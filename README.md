# Post-Acute Transitions Risk Engine

Team 11, Health Frontier NYC hackathon (Dec 4 to 5, 2026).

A care manager tool that follows a patient from hospital to skilled nursing facility and checks three risks against each other: medications, monitoring intensity (including communication with the patient and family), and facility fit. See [PROJECT.md](PROJECT.md) for the full context, demo story, data contract and plan.

## Repo layout

| Path | What |
| --- | --- |
| `PROJECT.md` | Project context and build plan |
| `data/cms/` | Real public CMS data for 439 NYC metro nursing homes and 80 home health agencies, with its own README |
| `data/synthetic/` | Synthetic demo patient, planted answer key, demo facility profiles |
| `scripts/pull_cms.py`, `scripts/build_readme.py` | Re-pull the CMS data and rebuild its README (Python standard library only) |
| `scripts/pick_demo_facilities.py` | Suggest real facilities for demo Facilities A, B and C |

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
- One synthetic demo patient, its planted answer key, and the demo facility profile file (`data/synthetic/`).

Everything else (the risk engines, AI extraction and explanation, the app, the audio briefing, the additional test patients and the evaluation) is built during the event.

## Data and privacy

- **No real patient data.** All patient data is synthetic and labeled as such.
- **Facility data is real and public** (CMS Provider Data Catalog). Facility names are real and shown in the demo, always with CMS cited as the source and the measurement period. We present what CMS reports, not our own verdict on a facility.
- Thresholds for tiers and facility flags are team-set demo values, not clinical standards.
