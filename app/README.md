# Care manager app

Review synthetic care transitions from `out/<id>/findings.json`. The app has no build step, backend writes, or external dependencies.

## Run the demo

From the repository root, generate findings offline and start a local server:

```sh
python3 -m med_engine.run data/synthetic/patient_record.json
python3 -m engine.pipeline data/synthetic/patient_record.json --raw-extraction engine/fixtures/SYN-001_raw_extraction.json --medication-findings output/SYN-001.medication.json
python3 -m http.server 8765 --bind 127.0.0.1
```

Open <http://localhost:8765/app/>. The server must serve the repository root so the app can read the findings and the tier descriptions in `engine/rules.json`. To load another generated synthetic patient's findings, add `?patient=SYN-002`, for example.

The timeline starts at hospital discharge when available. Use the stage buttons to review the three risk lanes. Open a finding's evidence to read the quotes and sources. The checklist shows the engine's stage-specific statuses, notes, and evidence from `tasks[].stage_statuses` and `tasks[].stage_details` when provided. Use **Open SNF day 4 alert** to see the new findings, the blocked tier step-down, and the tasks due.

Approve or dismiss records a local review only; select your decision again to return it to pending. **Record placement choice** saves one facility choice for the current patient and engine run. Select the choice again to clear it, or select another facility to replace it. Placement choices, checklist marks, and reviews stay in the current browser. They do not modify the findings file, medications, or placement.

CMS outcome measures show the measurement periods in the output. CMS Provider Information includes the processing date, not the underlying measurement dates. Staff languages and open beds are synthetic. The app does not infer missing values or supply facility attributes absent from the output.

The SYN-001 facility distances are approximate values from `data/synthetic/facility_profiles_synthetic.json`. They refer to Astoria or the synthetic patient's home, as stated in the profile. Other distances are shown as not reported.
