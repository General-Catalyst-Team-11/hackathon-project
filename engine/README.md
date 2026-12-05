# Engine (workstream 3): model on Modal, extraction, monitoring and facility rules, pipeline

Pattern: **AI extracts facts with exact quotes → plain rules make the call → findings.json.**

| File | What |
| --- | --- |
| `modal_serve.py` | vLLM OpenAI-compatible server on Modal (default `Qwen/Qwen2.5-32B-Instruct-AWQ`, L40S). Override with `LLM_MODEL`, `LLM_GPU` |
| `extract.py` | The one extraction call shared by all three vectors. Every quote is verified against its source document; unverified facts go to `rejected` |
| `rules.json` | Every threshold (team-set demo values, pending the clinician's table) |
| `rules_engine.py` | Monitoring tier, communication (sub-risk of monitoring), facility fit |
| `facilities.py` | CMS (real) + synthetic capabilities + NYC metro / national benchmarks; `python -m engine.facilities` writes `data/facilities.json` |
| `pipeline.py` | `patient_record.json` → `out/<id>/extraction.json` (cached by document hash) → `out/<id>/findings.json` |
| `score.py` | Quick "caught X of Y" against an answer key |
| `fixtures/SYN-001_raw_extraction.json` | Hand-written model output for SYN-001, to test the rules offline |

## Run

```
pip install -r engine/requirements.txt
export LLM_BASE_URL=https://<modal-workspace>--team11-llm-serve.modal.run/v1 LLM_API_KEY=... LLM_MODEL=extractor
python -m engine.pipeline data/synthetic/patient_record.json          # any patient record in the same format
python -m engine.score out/SYN-001/findings.json data/synthetic/expected_findings.json --vectors monitoring facility
# offline, no model:
python -m engine.pipeline data/synthetic/patient_record.json --raw-extraction engine/fixtures/SYN-001_raw_extraction.json
```

The scorer looks for `patient_record.json` beside the key (or accepts `--record`).
It checks exact patient-document quotes and reports external CMS and synthetic facility
citations separately. It checks severity on matched findings when specified and supports
`tier`, `calculated_tier`, `allowed_tier` and `blocked_by` in a finding or a stage under
`tiers` in a key. Expected blocker IDs may refer to the key's finding IDs or to gates
such as `G-1`. The CLI reports discrepancies without changing its exit status.

Any OpenAI-compatible endpoint works (hosted fallback: change the three env vars).

### Modal Endpoint (current setup)

Modal Model APIs cannot be paid with plan credits; Endpoints bill as normal compute, so credits apply. The workspace needs a payment method on file for any GPU.

```
modal workspace proxy-tokens create --name team11-extractor --json   # prints Modal-Key (wk-...) and Modal-Secret (ws-...)
modal workspace proxy-tokens allow <wk-id> main
modal endpoint create --name team11-extractor --model Qwen/Qwen3.6-27B-FP8
modal endpoint info team11-extractor --json                          # service_url once state is live (about 8 minutes)

export LLM_BASE_URL=<service_url>/v1 LLM_API_KEY=<wk-id>.<ws-secret> LLM_MODEL=team11-extractor
export LLM_DISABLE_THINKING=1 LLM_MAX_TOKENS=32000
```

Without `LLM_DISABLE_THINKING=1` Qwen3.6 can spend the whole budget reasoning and return empty content. Use the larger token budget above for strict-schema extraction. On a cache miss the client makes one strict-schema request, with no automatic retry or format fallback. Provider errors and truncated output fail extraction; rerun explicitly or use a saved raw fixture. The cache key covers the prompt version and the profile, stages, and documents sent to the model. Cache hits and offline fixtures still require exact quotes.

Deploy the model: `modal secret create team11-llm-key LLM_API_KEY=<key>` once, then `modal deploy engine/modal_serve.py`.

## Extraction contract (for the medication engine)

`extraction.json` → `facts[]`, each with `id`, `kind`, `document`, `quote` (exact span of the document), `date`, `stage`, plus by kind:

| kind | fields |
| --- | --- |
| `medication` | `drug`, `dose`, `route`, `frequency`, `action` (new, continue, hold, stop, resume, change, listed), `stop_date`, `reason` |
| `monitoring` | `factor` (mobility, cognition, caregiver, wound, vitals, readmission_risk), `level`, `value` |
| `communication` | `with` (patient, caregiver ids), `topics`, `teach_back`, `no_contact` |
| `change` | `category`, `description` |
| `care_need` | `need` (wound_care, iv_therapy, dialysis, respiratory_therapy, ...) |
| `caregiver_supervision` | `status` (confirmed, not_available, unknown) |

The pipeline calls `med_engine.run.run_record` with the same verified facts used by the other vectors. Structured medication lists remain the source for orders and per-stage comparisons. A quoted stop at the transition can resolve omission intent; the pipeline never calls the standalone medication judge. To override medication findings and tasks explicitly, pass `--medication-findings file.json` (a findings list or `{"findings", "tasks"}`). The pipeline writes all vectors and tasks to `out/<id>/findings.json` by default.

## Rules

- **Monitoring:** the thresholds and handoff rules are in [the clinical rules table](../docs/clinical_rules.md). Every stage is evaluated; Tier 3 requires documented stable vitals. In `tiers`, `tier` is the existing alias for `calculated_tier`; both are null if unscored. `allowed_tier` reflects caregiver supervision and open communication gates, and `blocked_by` identifies them.
- **Communication:** per-stage findings list the triggering C-1–C-7 rule IDs. Discharge-summary checklist items need evidence from that summary. A date-only event or related update cannot verify the 24-hour notification window.
- **Facility fit**: hard flags (special focus, abuse icon, 1 star); for Tier 1, adjusted RN hours below the NYC metro 25th percentile and short-stay outcomes worse than national (CMS); language mismatch and unmet care needs (synthetic capabilities).
