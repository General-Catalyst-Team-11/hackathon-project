import http.client
import json
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

from app.portal import flow
from app.portal.server import Handler, Portal


class PortalTest(unittest.TestCase):
    def test_shared_design_assets(self):
        with tempfile.TemporaryDirectory() as directory:
            with Portal(("127.0.0.1", 0), Path(directory) / "transfers.json") as server, patch.object(Handler, "log_message"):
                worker = threading.Thread(target=server.serve_forever)
                worker.start()
                connection = http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=5)
                try:
                    for file, media in (("tokens.css", "text/css"), ("components.css", "text/css"),
                                        ("icons.js", "text/javascript"), ("finding-pills.js", "text/javascript")):
                        with self.subTest(file=file):
                            connection.request("GET", f"/design/{file}")
                            response = connection.getresponse()
                            self.assertEqual(response.status, 200)
                            self.assertEqual(response.getheader("Content-Type"), f"{media}; charset=utf-8")
                            self.assertEqual(response.read(), (Path(__file__).resolve().parents[1] / "app/design" / file).read_bytes())
                finally:
                    connection.close()
                    server.shutdown()
                    worker.join()

    def test_facility_ranking_uses_allowed_tier_when_step_down_is_blocked(self):
        stage = "hospital_discharge"
        record = flow.read(flow.RECORDS["SYN-001"])
        output = {"tiers": {stage: {"tier": 2, "calculated_tier": 2, "allowed_tier": 1}}}
        recommendations = flow.rank(record, {"facts": []}, output, stage)
        self.assertTrue(recommendations)
        self.assertEqual({item["tier"] for item in recommendations}, {1})

    def test_followup_table_covers_current_finding_types_and_falls_back(self):
        types = {"interaction", "duplication", "duration", "allergy_conflict", "omission",
                 "dose", "tier", "communication_gap", "fit"}
        for finding_type in types | {"unknown"}:
            with self.subTest(finding_type=finding_type):
                finding = {"type": finding_type}
                tasks = flow.risk_followups([finding])[flow.risk_key(finding)]
                if finding_type == "unknown":
                    self.assertEqual([task["description"] for task in tasks],
                                     ["Verify the cited record and document your review."])
                else:
                    self.assertIn(len(tasks), range(2, 5))

    def test_facility_findings_at_distinct_stages_have_separate_reviews(self):
        profile = flow.create("SYN-001", "Simulated Epic import")
        profile["assigned"] = "335472"
        discharge = next(item for item in flow.view(profile)["assessment"]["findings"]["findings"]
                         if item["vector"] == "facility" and item["stages"] == ["hospital_discharge"])
        profile["reviews"][discharge["key"]] = "approved"

        flow.advance(profile)
        view = flow.view(profile)
        facility_findings = {item["stages"][0]: item for item in view["assessment"]["findings"]["findings"]
                             if item["vector"] == "facility" and item["concerns"] == discharge["concerns"]}
        admission = facility_findings["snf_admission"]
        self.assertEqual(facility_findings["hospital_discharge"]["key"], discharge["key"])
        self.assertNotEqual(admission["key"], discharge["key"])
        self.assertIn(admission["key"], view["changes"]["risks"])
        self.assertNotIn(discharge["key"], view["changes"]["risks"])
        self.assertEqual(view["reviews"][discharge["key"]], "approved")
        self.assertEqual(view["reviews"].get(admission["key"], admission["review_status"]), "pending")

    @patch.dict("os.environ", {"LLM_BASE_URL": ""})
    def test_new_task_evidence_clears_completion_without_status_change(self):
        profile = flow.create("SYN-005", "Synthetic upload")
        profile["assigned"] = "335791"
        flow.advance(profile)

        def metformin_task():
            return next(task for task in flow.view(profile)["assessment"]["findings"]["tasks"]
                        if "metformin" in task["concerns"])

        admission = metformin_task()
        profile["completed"][admission["key"]] = True
        flow.advance(profile)
        day4 = metformin_task()
        self.assertEqual(day4["key"], admission["key"])
        self.assertEqual(day4["description"], admission["description"])
        self.assertEqual(day4["status"], admission["status"])
        intake = {"source": "DOC-10",
                  "quote": "Metformin remains on hold; eating about 50 percent of meals, resume when eating normally."}
        self.assertNotIn(intake, admission["evidence"])
        self.assertIn(intake, day4["evidence"])
        self.assertIn(day4["key"], profile["changes"]["tasks"])
        self.assertNotIn(day4["key"], profile["completed"])

    def test_transfer_and_daily_documents(self):
        with tempfile.TemporaryDirectory() as directory, patch.dict("os.environ", {"LLM_BASE_URL": ""}):
            store = Path(directory) / "transfers.json"
            with Portal(("127.0.0.1", 0), store) as server, patch.object(Handler, "log_message"):
                worker = threading.Thread(target=server.serve_forever)
                worker.start()
                try:
                    self.exercise(server, store)
                finally:
                    server.shutdown()
                    worker.join()

    @patch.dict("os.environ", {"LLM_BASE_URL": "", "JUDGE": "stub"})
    def test_legacy_profile_loads_without_review_or_checklist_maps(self):
        profile = flow.create("SYN-001", "Simulated Epic import")
        del profile["reviews"], profile["completed"]
        with tempfile.TemporaryDirectory() as directory:
            store = Path(directory) / "transfers.json"
            saved = {profile["id"]: profile}
            store.write_text(json.dumps(saved))
            with Portal(("127.0.0.1", 0), store) as server:
                restored = flow.view(server.profiles[profile["id"]])
                self.assertEqual(restored["reviews"], {})
                self.assertEqual(restored["completed"], {})
                self.assertTrue(restored["assessment"]["followups"])
                self.assertEqual(flow.read(store), saved)

    def exercise(self, server, store):
        def request(path="/api/portal", payload=None, expect=200):
            with_connection = http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=5)
            try:
                with_connection.request("POST" if payload is not None else "GET", path,
                                        body=json.dumps(payload) if payload is not None else None,
                                        headers={"Content-Type": "application/json"})
                response = with_connection.getresponse()
                self.assertEqual(response.status, expect)
                body = response.read()
                return None if response.status == 204 and not body else json.loads(body)
            finally:
                with_connection.close()

        def act(action, role="hospital", expect=200, **fields):
            return request(payload={"action": action, "role": role, **fields}, expect=expect)

        def assert_failed_save_preserves(action, path="/api/portal"):
            before = request(path)
            saved = flow.read(store)
            with patch.object(server, "save", side_effect=OSError("simulated disk failure")):
                self.assertEqual(action(), {"error": "Could not save the transfer. Try again."})
            self.assertEqual(request(path), before)
            self.assertEqual(flow.read(store), saved)

        request("/favicon.ico", expect=204)
        self.assertEqual(request("/samples/SYN-001-discharge-packet.json"),
                         flow.read(flow.DATA / "patient_record.json"))
        self.assertEqual(request("/samples/SYN-002-discharge-packet.json"),
                         flow.read(flow.DATA / "patients/SYN-002/patient_record.json"))
        request("/samples/SYN-003-discharge-packet.json", expect=404)
        act("upload", record={"patient": {"id": "SYN-001"}}, expect=400)
        with patch.object(server, "save", side_effect=OSError("simulated disk failure")) as failed_save:
            failure = {"error": "Could not save the transfer. Try again."}
            self.assertEqual(act("epic", expect=500), failure)
            self.assertEqual(act("upload", record=flow.read(flow.RECORDS["SYN-001"]), expect=500), failure)
            self.assertEqual(failed_save.call_count, 2)
            self.assertEqual(request()["profiles"], [])
            self.assertFalse(store.exists())
        packet = flow.read(flow.RECORDS["SYN-002"])
        self.assertEqual(packet, request("/samples/SYN-002-discharge-packet.json"))
        offline = act("upload", record=packet)
        self.assertEqual(offline["patient_id"], "SYN-002")
        self.assertIn("not scored", " ".join(offline["assessment"]["limits"]))
        self.assertEqual(offline["assessment"]["tiers"], {})
        self.assertNotIn("DOC-10", offline["assessment"]["documents"])
        self.assertTrue(all(r["tier"] is None for r in offline["assessment"]["recommendations"]))
        self.assertEqual(act("upload", record=packet), {**offline, "already_exists": True})

        discharge = act("epic")
        pid = discharge["id"]
        self.assertNotIn("already_exists", discharge)
        self.assertIn(pid, flow.read(store))
        self.assertEqual(discharge["source"], "Simulated Epic import")
        self.assertEqual(discharge["assessment"]["tiers"]["hospital_discharge"]["tier"], 1)
        self.assertNotIn("DOC-07", discharge["assessment"]["documents"])
        self.assertNotIn("DOC-10", discharge["assessment"]["documents"])
        options = discharge["assessment"]["recommendations"]
        self.assertEqual(len(options), 3)
        self.assertEqual((options[0]["ccn"], options[0]["top"]), ("335791", True))
        self.assertFalse(next(item for item in options if item["ccn"] == "335838")["available"])
        act("assign", id=pid, ccn="335838", expect=400)
        assert_failed_save_preserves(lambda: act("assign", id=pid, ccn="335791", expect=500))
        act("assign", id=pid, ccn="335791")

        repeated = act("epic")
        self.assertTrue(repeated["already_exists"])
        self.assertEqual(repeated["id"], pid)
        self.assertEqual(repeated["assigned"], "335791")
        self.assertEqual(act("upload", record=flow.read(flow.RECORDS["SYN-001"])), repeated)
        self.assertEqual({item["id"] for item in request()["profiles"]}, {offline["id"], pid})
        self.assertEqual(set(flow.read(store)), {offline["id"], pid})

        self.assertEqual(request("/api/portal?role=snf&facility=335472")["profiles"], [])
        inbox_path = "/api/portal?role=snf&facility=335791"
        inbox = request(inbox_path)["profiles"]
        self.assertEqual(len(inbox), 1)
        self.assertFalse(inbox[0]["seen"])
        act("open", role="snf", id=pid, facility="335472", expect=400)

        def snf(action, **fields):
            if action in ("advance", "complete"):
                current = request(inbox_path)["profiles"][0]
                fields.setdefault("stage", current["stage"])
                if action == "complete":
                    tasks = current["assessment"]["findings"]["tasks"]
                    fields.setdefault("version", next((t["version"] for t in tasks if t["key"] == fields["key"]),
                                                      fields["key"]))
            return act(action, role="snf", id=pid, facility="335791", **fields)

        assert_failed_save_preserves(lambda: snf("open", expect=500), inbox_path)
        opened = snf("open")
        self.assertTrue(opened["seen"])
        def followups(profile, finding_type):
            assessment = profile["assessment"]
            finding = next(item for item in assessment["findings"]["findings"] if item["type"] == finding_type)
            return assessment["followups"][finding["key"]]

        omission_check = followups(opened, "omission")[0]["key"]
        tier_check = followups(opened, "tier")[0]["key"]
        assert_failed_save_preserves(lambda: snf("complete", key=omission_check, done=True, expect=500), inbox_path)
        for key in (omission_check, tier_check):
            snf("complete", key=key, done=True)
        stored = request("/api/portal?role=snf&facility=335791")["profiles"][0]["completed"]
        self.assertTrue(stored[omission_check])
        self.assertTrue(stored[tier_check])
        assert_failed_save_preserves(lambda: snf("advance", expect=500), inbox_path)
        admission = snf("advance")
        self.assertEqual(admission["stage"], "snf_admission")
        self.assertEqual(flow.read(store)[pid]["stage"], "snf_admission")
        self.assertIn("DOC-07", admission["assessment"]["documents"])
        self.assertNotIn("DOC-10", admission["assessment"]["documents"])
        admission_check = followups(admission, "omission")[0]["key"]
        self.assertNotEqual(admission_check, omission_check)
        self.assertNotIn(omission_check, admission["completed"])
        self.assertNotIn(admission_check, admission["completed"])
        self.assertTrue(admission["completed"][tier_check])
        stale = snf("advance", stage="hospital_discharge", expect=409)
        self.assertIn("stage changed", stale["error"])
        self.assertEqual(request(inbox_path)["profiles"][0]["stage"], "snf_admission")
        snf("complete", key=omission_check, done=True, expect=409)
        task = admission["assessment"]["findings"]["tasks"][0]
        self.assertIn("SNF admission orders record the hold", task["description"])
        admission_task = task
        snf("complete", key=task["key"], done=True)
        day4 = snf("advance")
        self.assertEqual(day4["stage"], "snf_day4")
        self.assertIn("DOC-10", day4["assessment"]["documents"])
        task = day4["assessment"]["findings"]["tasks"][0]
        self.assertEqual(task["status"], "overdue")
        self.assertNotIn(task["key"], day4["completed"])
        self.assertEqual(task["key"], admission_task["key"])
        self.assertNotEqual(task["version"], admission_task["version"])
        snf("complete", key=task["key"], done=True, version=admission_task["version"], expect=409)
        snf("complete", key=task["key"], done=True, stage="snf_admission", expect=409)
        self.assertNotIn(task["key"], flow.read(store)[pid]["completed"])
        findings = day4["assessment"]["findings"]["findings"]
        bleeding = next(item for item in findings if item["type"] == "interaction" and "ibuprofen" in item["concerns"])
        self.assertIn(bleeding["key"], day4["changes"]["risks"])
        interaction_tasks = day4["assessment"]["followups"][bleeding["key"]]
        self.assertTrue(any("bleeding each shift" in task["description"] for task in interaction_tasks))
        self.assertTrue(any(item["type"] == "communication_gap" for item in findings))
        gap = next(item for item in findings if item["type"] == "communication_gap" and item["stages"] == ["snf_day4"])
        self.assertIn(gap["id"], day4["assessment"]["tiers"]["snf_day4"]["blocked_by"])
        with patch.object(flow.extract, "extract", side_effect=AssertionError("Unexpected model call")):
            dismissed = snf("review", key=gap["key"], status="dismissed")
            reopened = snf("review", key=gap["key"], status="pending")
        self.assertNotIn("_extraction", dismissed["assessment"])
        self.assertNotIn(gap["id"], dismissed["assessment"]["tiers"]["snf_day4"]["blocked_by"])
        self.assertIn("G-1", dismissed["assessment"]["tiers"]["snf_day4"]["blocked_by"])
        self.assertIn(gap["id"], reopened["assessment"]["tiers"]["snf_day4"]["blocked_by"])
        assert_failed_save_preserves(
            lambda: snf("review", key=bleeding["key"], status="approved", expect=500), inbox_path)
        snf("review", key=bleeding["key"], status="approved")
        self.assertEqual(flow.read(store)[pid]["reviews"][bleeding["key"]], "approved")
