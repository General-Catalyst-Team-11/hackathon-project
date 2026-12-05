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
                    self.exercise(server.server_port, store)
                finally:
                    server.shutdown()
                    worker.join()

    def exercise(self, port, store):
        def request(path="/api/portal", payload=None, expect=200):
            with_connection = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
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

        request("/favicon.ico", expect=204)
        act("upload", record={"patient": {"id": "SYN-001"}}, expect=400)
        packet = flow.read(flow.RECORDS["SYN-002"])
        offline = act("upload", record=packet)
        self.assertEqual(offline["patient_id"], "SYN-002")
        self.assertIn("not scored", " ".join(offline["assessment"]["limits"]))
        self.assertEqual(offline["assessment"]["tiers"], {})
        self.assertNotIn("DOC-10", offline["assessment"]["documents"])
        self.assertTrue(all(r["tier"] is None for r in offline["assessment"]["recommendations"]))
        self.assertEqual(act("upload", record=packet), {**offline, "already_exists": True})

        discharge = act("epic")
        pid = discharge["id"]
        self.assertEqual(discharge["source"], "Simulated Epic import")
        self.assertEqual(discharge["assessment"]["tiers"]["hospital_discharge"]["tier"], 1)
        self.assertNotIn("DOC-07", discharge["assessment"]["documents"])
        self.assertNotIn("DOC-10", discharge["assessment"]["documents"])
        options = discharge["assessment"]["recommendations"]
        self.assertEqual(len(options), 3)
        self.assertEqual((options[0]["ccn"], options[0]["top"]), ("335791", True))
        self.assertFalse(next(item for item in options if item["ccn"] == "335838")["available"])
        act("assign", id=pid, ccn="335838", expect=400)
        act("assign", id=pid, ccn="335791")

        repeated = act("epic")
        self.assertTrue(repeated["already_exists"])
        self.assertEqual(repeated["id"], pid)
        self.assertEqual(repeated["assigned"], "335791")
        self.assertEqual(act("upload", record=flow.read(flow.RECORDS["SYN-001"])), repeated)
        self.assertEqual({item["id"] for item in request()["profiles"]}, {offline["id"], pid})
        self.assertEqual(set(flow.read(store)), {offline["id"], pid})

        self.assertEqual(request("/api/portal?role=snf&facility=335472")["profiles"], [])
        inbox = request("/api/portal?role=snf&facility=335791")["profiles"]
        self.assertEqual(len(inbox), 1)
        self.assertFalse(inbox[0]["seen"])
        act("open", role="snf", id=pid, facility="335472", expect=400)

        def snf(action, **fields):
            return act(action, role="snf", id=pid, facility="335791", **fields)

        opened = snf("open")
        self.assertTrue(opened["seen"])
        admission = snf("advance")
        self.assertEqual(admission["stage"], "snf_admission")
        self.assertIn("DOC-07", admission["assessment"]["documents"])
        self.assertNotIn("DOC-10", admission["assessment"]["documents"])
        task = admission["assessment"]["findings"]["tasks"][0]
        self.assertIn("SNF admission orders record the hold", task["description"])
        snf("complete", key=task["key"], done=True)
        day4 = snf("advance")
        self.assertEqual(day4["stage"], "snf_day4")
        self.assertIn("DOC-10", day4["assessment"]["documents"])
        task = day4["assessment"]["findings"]["tasks"][0]
        self.assertEqual(task["status"], "overdue")
        self.assertNotIn(task["key"], day4["completed"])
        findings = day4["assessment"]["findings"]["findings"]
        bleeding = next(item for item in findings if item["type"] == "interaction" and "ibuprofen" in item["concerns"])
        self.assertIn(bleeding["key"], day4["changes"]["risks"])
        self.assertTrue(any(item["type"] == "communication_gap" for item in findings))
        snf("review", key=bleeding["key"], status="approved")
        self.assertEqual(flow.read(store)[pid]["reviews"][bleeding["key"]], "approved")
