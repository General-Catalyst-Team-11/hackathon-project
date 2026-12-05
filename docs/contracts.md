# Shared data contracts

## Portal transfer

[`app/portal/flow.py`](../app/portal/flow.py) defines the shared shape. `flow.create` initializes the persisted record; `flow.view` builds the response. `GET /api/portal` returns `{profiles, facilities}`, where each facility has a `ccn` and `name`. Updates use `POST /api/portal`.

| Field | Shape |
| --- | --- |
| `id`, `patient_id`, `name`, `source` | Synthetic patient and intake identifiers/display text. The current transfer ID equals the patient ID. |
| `stage`, `assigned`, `seen` | Stage is `hospital_discharge`, `snf_admission`, or `snf_day4`. Assigned is a facility CCN or null; seen is a boolean. |
| `reviews`, `completed`, `changes` | Risk key to review status; checklist key to boolean; null or `{risks, tasks, documents}` with changed keys and a new-document count. |
| `assessment` | `findings` (engine or partial assessment result), `limits` (strings), `documents` (IDs), and `recommendations` (facility matches). |
| Optional workflow fields | `marketplace` holds an offer token and per-CCN offers. `receipt` is null or the selected decision record with `offer`, `status`, and optional plan, rationale, or call/amendment details. `rejections`, `placement_messages`, `hospital_review`, and `hospital_reply` record review history when present. |

The full API view adds `discharge_status`, `referral`, `receiving_fit`, and, on the hospital side, `summary` and `marketplace_candidates`. The enriched assessment adds `risks`, `tier_finding`, `tiers` with cadence and setting, `followups`, and `snf_guidance`; findings have a portal `key`, and tasks have a `key` and `version`. A facility's pending or provisional marketplace offer is exposed as its `receipt` with `marketplace_receipt: true`, not as an assignment. Closed offers are returned as a reduced profile with no assessment.

Use the server-provided offer tokens and item keys. Stale offers, stages, or checklist versions can return HTTP 409. Marketplace placement is recorded only after hospital approval of a provisional SNF plan.

## Engine findings (schema 0.1)

[`engine/pipeline.py`](../engine/pipeline.py) writes `out/<id>/findings.json`. The timeline consumes this file; the portal embeds an assessment instead of reading the file.

- Metadata: `schema_version: "0.1"`, `_synthetic`, `patient_id`, `generated_at`, `model`, `rules_version`, and `extraction_stats`.
- `findings`: items with `id`, `vector`, `type`, `concerns`, `stages`, `severity`, `explanation`, `evidence` (source and exact quote), `missing_information`, `review_status`, and optional details such as `subtype` or `risk_factors`.
- `tasks`: checklist items with status, description, and evidence; may include stage-specific `stage_statuses` and `stage_details`.
- `tiers`: stage to `{tier, missing}`. `facilities` and `facility_alternatives` contain CCNs, context, and source periods; evaluated facilities also identify stage, role, tier, and flags.

Without verified extraction, a portal assessment may contain medication findings and tasks only, with empty tiers and facility results. This fallback is not a full engine 0.1 file. Keep shared fields stable and flag contract changes in the PR title or description.
