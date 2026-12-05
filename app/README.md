# Care manager app

## Two-role transfer portal

From the repository root, run `python3 -m app.portal.server --port 8877` and open <http://localhost:8877/>. It runs on loopback and stores synthetic transfer state in `out/portal/transfers.json`. The store contains only SYN-001 and SYN-002. On startup, the portal retains the first saved profile per demo patient and seeds any missing profile. To start both patients at discharge without changing the old store, pass a new path such as `--store out/portal/fresh-demo.json`.

1. In the hospital role, select **Refresh** under **Epic live feed · FHIR** to reassess the bundled SYN-001 record and watch the assessment checks. The **Last synced** time updates after a successful refresh. The file upload is not exposed in the workspace; the bundled [SYN-001](portal/samples/SYN-001-discharge-packet.json) and [SYN-002](portal/samples/SYN-002-discharge-packet.json) packets are available in the repository. Use the risk review assistant to ask for evidence, record a review, or note a proposed mitigation.
2. Review the three demo SNFs. Rank order uses the existing facility checks, synthetic availability, monitoring tier, and source-backed distance when known. Choose a facility and record the nurse's decision.
3. Select the **SNF nurse** tab. Open the incoming transfer and review its risks and the receiving assistant's guidance. Reject with a reason to return it to the hospital queue, or accept to open the care-plan and daily-document workflow.
4. To review the care plan with the hospital, write your synthesis, draft the call script, mark the call done, and record agreed amendments. The hospital sees amendments read-only. Both assistants are scripted and work offline.

The portal uses demo roles and is not an authenticated clinical system. Do not upload real patient files. The saved extraction for SYN-001 works offline. The other included records receive medication findings only if no extraction service is configured. Configured extraction uses the existing engine (see `engine/README.md`); if extraction is unavailable, the portal labels unscored risks. The daily update action reveals the next bundled synthetic documents, not a live feed. No medications, beds, or real placements are changed.

## Standalone timeline

Review synthetic care transitions from `out/<id>/findings.json`. The app has no build step, backend writes, or external dependencies.

### Run the standalone demo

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
