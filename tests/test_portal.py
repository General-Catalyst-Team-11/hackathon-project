import http.client
import json
import tempfile
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

from app.portal import flow
from app.portal.agents import placement_agent
from app.portal.server import Handler, Portal


class PortalTest(unittest.TestCase):
    def test_demo_reset_restores_marcus_brooks_and_snf_settings(self):
        def exercise(request):
            ccn, pid = "335791", "SYN-109"
            path = f"/api/portal?role=snf&facility={ccn}"
            def marcus(inbox):
                return next(row for row in inbox["profiles"] if row["id"] == pid)

            initial = request(path)
            original = marcus(initial)["receipt"]
            self.assertEqual(original["status"], "pending")
            self.assertFalse(original.get("plan"))
            receiving = {"role": "snf", "facility": ccn}
            request(payload={**receiving, "action": "save-snf-marketplace", "capabilities": {"beds_open_today": 50},
                             "criteria": {"programs_to_fill": ["Stroke rehab"], "tier_1_admissions_per_day": 20}})
            offer = {**receiving, "id": pid, "offer": original["offer"]}
            draft = request(payload={**offer, "action": "draft-plan"})["receipt"]
            sent = request(payload={**offer, "action": "accept-transfer", "use_draft": True,
                                    "draft_id": draft["draft_id"]})["receipt"]
            self.assertEqual(sent["status"], "provisional")
            self.assertTrue(sent["plan"])
            edited = request(path)["snf_market"]
            self.assertEqual(edited["held"], initial["snf_market"]["held"] + 1)
            self.assertEqual(edited["capabilities"]["beds_open_today"], 50)
            self.assertEqual(edited["criteria"]["tier_1_admissions_per_day"]["value"], 20)

            self.assertEqual(request(payload={"role": "hospital", "action": "reset-demo"}), {"reset": True})
            restored = request(path)
            self.assertEqual(restored["snf_market"], initial["snf_market"])
            self.assertEqual({row["id"] for row in request()["profiles"]}, set(flow.DEMO_PATIENTS))
            receipt = marcus(restored)["receipt"]
            self.assertEqual(receipt["status"], "pending")
            for key in ("plan", "draft_plan", "draft_id"):
                self.assertFalse(receipt.get(key))
            self.assertFalse(receipt.get("seen"))

        self.run_marketplace(exercise, flow.DEMO_PATIENTS)

    def test_receiving_marketplace_criteria_fit_and_offer(self):
        def exercise(request):
            ccn = "335791"
            path = f"/api/portal?role=snf&facility={ccn}"
            request(payload={"action": "send-marketplace", "id": "SYN-005", "role": "hospital"})
            inbox = request(path)
            facility = inbox["snf_market"]
            criteria = facility["criteria"]
            self.assertEqual(set(criteria["payers_accepted"]["value"]), {"Medicare", "Medicare Advantage", "Medicaid"})
            for key in ("programs_to_fill", "tier_1_admissions_per_day", "bed_hold"):
                self.assertEqual(criteria[key]["status"], "placeholder")
            self.assertEqual(criteria["readmission_risk"]["value"], "show, don't filter")
            public = {row["key"]: row for row in facility["public_record"]}
            self.assertEqual(public["overall_rating"]["value"], 4)
            self.assertEqual(public["qrp_dtc_rs_rate_pct"]["value"], 62.41)
            self.assertTrue(all(row["period"] and "CMS" in row["source"] for row in public.values()))
            cases = {row["id"]: row for row in inbox["profiles"]}
            for patient, support in (("SYN-003", "with_plan"), ("SYN-005", "yes")):
                referral = cases[patient]
                self.assertEqual(referral["can_support"], support)
                self.assertEqual(referral["criteria_fit"], "unknown")
                self.assertIsNone(referral["exchange_patient"]["payer"])
                kinds = [item["kind"] for item in referral["snf_next_actions"]]
                self.assertEqual(kinds[0], "ask_hospital")
                self.assertIn("decide", kinds)
                self.assertIn("send_offer", kinds)
                self.assertEqual(next(row for row in referral["needs"] if row["need"] == "Memory care")["verdict"], "Your call")
            blocked = request("/api/portal?role=snf&facility=335838")
            self.assertEqual(blocked["snf_market"]["capabilities"]["beds_open_today"], 0)
            self.assertTrue(any(row["patient_id"] == "SYN-005" and "No open beds" in row["support_reason"]
                                for row in blocked["snf_excluded"]))
            request(payload={"action": "save-snf-profile", "role": "snf", "facility": ccn,
                             "profile": {"max_monitoring_tier": 3}})
            offer = {"role": "snf", "facility": ccn, "id": "SYN-003", "offer": cases["SYN-003"]["receipt"]["offer"]}
            draft = request(payload={**offer, "action": "draft-plan"})["receipt"]
            sent = request(payload={**offer, "action": "accept-transfer", "use_draft": True,
                                    "draft_id": draft["draft_id"]})["receipt"]
            self.assertEqual(sent["status"], "provisional")
            self.assertTrue(sent["plan"]["snf_reviewed"])
            self.assertTrue(any(row["evidence"] for row in sent["plan"]["adjustments"]))
            self.assertEqual(request(path)["snf_market"]["held"], facility["held"] + 1)
            denied = request(payload={"role": "snf", "facility": ccn, "id": "SYN-005", "action": "reject-transfer",
                                      "offer": cases["SYN-005"]["receipt"]["offer"], "note": "Needs clarification."})
            self.assertEqual(denied["receipt"]["status"], "rejected")
        with patch("app.portal.server.SEED_PLACEMENTS", {"SYN-003": "pending"}):
            self.run_marketplace(exercise, ("SYN-003", "SYN-005"))

    def test_exchange_actions_follow_current_offers_and_cite_evidence(self):
        def exercise(request):
            def act(action, expect=200, **fields):
                return request(payload={"action": action, "id": "SYN-001", "role": "hospital", **fields}, expect=expect)

            sent = act("send-marketplace")
            version = sent["marketplace"]["offer"]
            self.assertNotIn("approve_plan", [a["kind"] for a in sent["next_actions"]])
            for ccn in sent["marketplace_candidates"]:
                act("accept-transfer", role="snf", facility=ccn, offer=version)
            current = next(item for item in request()["profiles"] if item["id"] == "SYN-001")
            actions = current["next_actions"]
            self.assertEqual(actions[0]["kind"], "approve_plan")
            self.assertEqual(actions[0]["target"]["ccn"], "335791")
            self.assertLessEqual(len(actions), 3)
            self.assertTrue(all(item["requires_human"] and item["evidence"] for item in actions))
            act("approve-plan", role="snf", facility="335791", ccn="335791", offer=version, expect=409)
            act("update-plan", role="snf", facility="335791", ccn="335791", offer=version, expect=409)
            act("deny-plan", ccn="335791", offer=version, expect=400)
            denied = act("deny-plan", ccn="335791", offer=version, note="Follow-up coverage unconfirmed.")
            self.assertTrue(all(item["target"].get("ccn") != "335791" for item in denied["next_actions"]))
            adjustment = denied["marketplace"]["offers"]["335472"]["plan"]["adjustments"][0]
            revised = act("update-plan", ccn="335472", offer=version, adjustment=0,
                          previous=adjustment["proposal"], note="Confirm interpreter coverage before teach-back.")
            self.assertIn("hospital_note", revised["marketplace"]["offers"]["335472"]["plan"]["adjustments"][0])
            act("update-plan", ccn="335472", offer=version, adjustment=0, previous=adjustment["proposal"],
                note="Obsolete plan note.", expect=409)
            act("approve-plan", ccn="335472", offer=version, nurse="Demo nurse", expect=409)
            revision = revised["marketplace"]["offers"]["335472"]["revision"]
            self.assertEqual(revised["next_actions"][0]["target"]["revision"], revision)
            revised_again = act("update-plan", ccn="335472", offer=version, revision=revision, adjustment=0,
                                previous="Confirm interpreter coverage before teach-back.", note="Verify interpreter before the call.")
            act("approve-plan", ccn="335472", offer=version, revision=revision, nurse="Demo nurse", expect=409)
            placed = act("approve-plan", ccn="335472", offer=version, nurse="Demo nurse",
                         revision=revised_again["marketplace"]["offers"]["335472"]["revision"])
            self.assertEqual(placed["next_actions"], [])
            self.assertEqual(placed["marketplace"]["offers"]["335472"]["approved_by"], "Demo nurse")
        self.run_marketplace(exercise)

    def test_persona_routes_and_snf_scope(self):
        def exercise(request):
            path = "/api/personas?patient=SYN-001"
            data = request(path)
            self.assertEqual(data["hospital"]["persona"], "hospital")
            self.assertEqual(data["patient"]["persona"], "patient")
            self.assertEqual({s["id"] for s in data["snfs"]}, {"335472", "335791", "335838"})
            gate = next(p for p in data["patient"]["parameters"] if p["key"] == "caregiver_supervision")
            self.assertEqual((gate["value"], gate["status"]), (None, "missing"))
            index = request("/api/personas/index")["parameters"]
            self.assertEqual({p["persona"] for p in index}, {"hospital", "patient", "snf"})
            self.assertTrue(all({"key", "label", "source", "effect", "rule"} <= p.keys() for p in index))
            request(path + "&role=snf&facility=335791", expect=404)
            request(payload={"action": "send-marketplace", "id": "SYN-001", "role": "hospital"})
            request(path + "&role=snf&facility=335838", expect=404)
            snf = request(path + "&role=snf&facility=335791")
            self.assertEqual([s["id"] for s in snf["snfs"]], ["335791"])
            receiving, = request("/api/portal?role=snf&facility=335791")["profiles"]
            self.assertNotIn("marketplace", receiving)
            self.assertEqual(set(receiving["fit_verdict"]), {"335791"})
            self.assertEqual(receiving["next_actions"], [])
        self.run_marketplace(exercise)

    def test_fit_verdicts_and_unreported_capacity_action(self):
        profile = flow.create("SYN-001", "Test")
        match = next(m for m in profile["assessment"]["recommendations"] if m["ccn"] == "335791")
        for hard, flags, beds, state, label in (
            (["hard"], [], 2, "critical", "Excluded"),
            ([], [], 2, "confirmed", "Strong fit"),
            ([], ["one", "two"], 2, "review", "2 flags"),
            ([], [], None, "neutral", "Can't rank: capacity unknown"),
        ):
            verdict = placement_agent.fit_verdict({**match, "hard": hard, "fit": flags, "other": [],
                "context": {**match["context"], "beds_open_today_synthetic": beds}})
            self.assertEqual((verdict["state"], verdict["label"]), (state, label))
        data = flow.persona_view(profile)
        profile = flow.view(profile)
        snf = next(s for s in data["snfs"] if s["id"] == "335838")
        param = next(p for p in snf["parameters"] if p["key"] == "beds_open_today")
        param.update(value=None, status="missing")
        actions = placement_agent.next_actions(profile, data)
        contact = next(a for a in actions if a["kind"] == "contact_facility")
        self.assertEqual(contact["target"]["ccn"], "335838")
        self.assertNotIn(profile["name"], contact["target"]["draft"])
        self.assertEqual(contact["evidence"][0]["quote"], "beds_open_today: (blank)")
        for status in ("placed_elsewhere", "plan_denied"):
            profile["marketplace"] = {"offers": {"335838": {"status": status}}}
            self.assertNotIn("contact_facility", [a["kind"] for a in placement_agent.next_actions(profile, data)])

    def test_marketplace_broadcast_provisional_acceptance_and_first_approval(self):
        def exercise(request):
            pid = "SYN-001"
            def act(action, facility=None, expect=200, **fields):
                return request(payload={"action": action, "id": pid,
                                        "role": "snf" if facility else "hospital", "facility": facility,
                                        **fields}, expect=expect)
            def inbox(ccn):
                return request(f"/api/portal?role=snf&facility={ccn}")["profiles"]
            initial = next(p for p in request()["profiles"] if p["id"] == pid)
            self.assertEqual(initial["discharge_status"], "needs_new_discharge")
            self.assertEqual(set(initial["marketplace_candidates"]), {"335472", "335791"})
            sent = act("send-marketplace")
            self.assertEqual(sent["discharge_status"], "tasks_pending_from_snf_nurse")
            self.assertIsNone(sent["assigned"])
            offer = sent["marketplace"]["offer"]
            self.assertFalse(inbox("335838"))
            for ccn in initial["marketplace_candidates"]:
                item, = inbox(ccn)
                self.assertEqual(item["receipt"]["offer"], offer)
                self.assertEqual(item["receipt"]["status"], "pending")
                opened = act("open", ccn, offer=offer)
                self.assertEqual([m["author"] for m in opened["placement_messages"]], ["hospital", "snf", "hospital"])
                self.assertIn("atorvastatin", opened["placement_messages"][1]["message"].lower())
                self.assertNotIn("marketplace", opened)
                act("open", ccn, offer=offer)
                self.assertEqual(len(inbox(ccn)[0]["placement_messages"]), 3)
            with ThreadPoolExecutor(max_workers=2) as workers:
                responses = list(workers.map(lambda ccn: act("accept-transfer", ccn,
                                                            offer=offer, reason="Staffing confirmed."),
                                             initial["marketplace_candidates"]))
            self.assertTrue(all(item["receipt"]["status"] == "provisional" for item in responses))
            draft = inbox("335472")[0]["receipt"]["plan"]
            self.assertEqual(draft["status"], "draft")
            adjustment = next(item for item in draft["adjustments"] if "CG-1 prefers Spanish" in item["gap"])
            self.assertEqual(len(adjustment["evidence"]), 2)
            awaiting = next(p for p in request()["profiles"] if p["id"] == pid)
            self.assertEqual(awaiting["discharge_status"], "awaiting_snf_placement")
            self.assertIsNone(awaiting["assigned"])
            act("advance", "335472", offer=offer, stage="hospital_discharge", expect=409)
            with ThreadPoolExecutor(max_workers=2) as workers:
                decisions = list(workers.map(lambda ccn: act("approve-plan", ccn=ccn, offer=offer, expect=(200, 409)),
                                             initial["marketplace_candidates"]))
            self.assertEqual(sum("error" in item for item in decisions), 1)
            winner = next(item for item in decisions if "error" not in item)
            self.assertEqual(winner["discharge_status"], "placed_in_snf")
            self.assertEqual(winner["stage"], "hospital_discharge")
            self.assertEqual(winner["receipt"]["plan"]["status"], "approved")
            ccn = winner["assigned"]
            other = next(item for item in initial["marketplace_candidates"] if item != ccn)
            self.assertEqual(inbox(other)[0]["receipt"]["status"], "placed_elsewhere")
            self.assertNotIn("assessment", inbox(other)[0])
            self.assertEqual(inbox(other)[0]["receiving_fit"], {
                "score": next(m for m in initial["assessment"]["recommendations"]
                              if m["ccn"] == other)["placement_fit"]["score"],
                "reasons": [],
            })
            self.assertTrue(any("Staffing confirmed." in m["message"] for m in winner["placement_messages"]))
            act("withdraw-marketplace", offer=offer, expect=409)
            act("advance", ccn, offer="old-offer", stage="hospital_discharge", expect=409)
            placed = act("advance", ccn, offer=offer, stage="hospital_discharge")
            self.assertEqual(placed["discharge_status"], "placed_in_snf")
            self.assertEqual(placed["stage"], "snf_admission")
        self.run_marketplace(exercise)

    def test_marketplace_rank_denial_and_reset(self):
        def exercise(request):
            def act(action, pid="SYN-001", role="hospital", expect=200, **fields):
                return request(payload={"action": action, "id": pid, "role": role, **fields}, expect=expect)
            first = act("send-marketplace")["marketplace"]["offer"]
            act("send-marketplace", "SYN-002")
            ccn = "335472"
            path = f"/api/portal?role=snf&facility={ccn}"
            inbox = request(path)["profiles"]
            self.assertEqual([p["id"] for p in inbox], ["SYN-002", "SYN-001"])
            self.assertGreater(inbox[0]["receiving_fit"]["score"], inbox[1]["receiving_fit"]["score"])
            self.assertEqual(inbox[0]["receiving_fit"], {
                "score": 83,
                "reasons": ["adjusted RN hours 0.36 per resident day, bottom quarter of NYC metro (below 0.49; median 0.65)",
                            "discharge to community 30.86%, worse than the national rate", "Reported open beds: 3"],
            })
            self.assertNotEqual(inbox[0]["referral"]["hospital"], inbox[1]["referral"]["hospital"])
            for referral in inbox:
                match = next(m for m in referral["assessment"]["recommendations"] if m["ccn"] == ccn)
                self.assertEqual(match["placement_fit"], referral["receiving_fit"])
            act("accept-transfer", role="snf", facility=ccn, offer=first)
            act("deny-plan", ccn=ccn, offer=first, expect=400)
            denied = act("deny-plan", ccn=ccn, offer=first, note="Interpreter not confirmed.")
            self.assertEqual(denied["discharge_status"], "tasks_pending_from_snf_nurse")
            self.assertEqual(denied["marketplace"]["offers"]["335791"]["status"], "pending")
            self.assertNotIn(ccn, denied["marketplace_candidates"])
            self.assertEqual(request(path)["profiles"][-1]["receipt"]["status"], "plan_denied")
            act("accept-transfer", role="snf", facility=ccn, offer=first, expect=409)
            act("withdraw-marketplace", offer=first)
            resent = act("send-marketplace", offer=first)
            self.assertNotIn(ccn, resent["marketplace"]["offers"])
            act("approve-plan", ccn=ccn, offer=first, expect=409)
            act("reset-demo", role="snf", expect=400)
            act("reset-demo")
            profiles = request()["profiles"]
            self.assertEqual({p["id"] for p in profiles}, {"SYN-001", "SYN-002"})
            for p in profiles:
                self.assertEqual(p["discharge_status"], "needs_new_discharge")
                self.assertNotIn("marketplace", p)
                self.assertNotIn("rejections", p)
            self.assertFalse(request(path)["profiles"])
        self.run_marketplace(exercise)

    def test_marketplace_withdraw_and_all_reject(self):
        def exercise(request):
            def act(action, ccn=None, expect=200, **fields):
                return request(payload={"action": action, "id": "SYN-001", "facility": ccn,
                                        "role": "snf" if ccn else "hospital", **fields}, expect=expect)
            def hospital():
                return next(p for p in request()["profiles"] if p["id"] == "SYN-001")
            first = act("send-marketplace")["marketplace"]["offer"]
            withdrawn = act("withdraw-marketplace", offer=first)
            self.assertEqual(withdrawn["discharge_status"], "needs_new_discharge")
            self.assertTrue(all(o["status"] == "withdrawn" for o in withdrawn["marketplace"]["offers"].values()))
            act("accept-transfer", "335791", offer=first, expect=409)
            act("send-marketplace", expect=409)
            second = act("send-marketplace", offer=first)["marketplace"]["offer"]
            self.assertNotEqual(first, second)
            reopened = act("open", "335791", offer=second)
            self.assertEqual(len(reopened["placement_messages"]), 3)
            self.assertEqual({msg["offer"] for msg in reopened["placement_messages"]}, {second})
            self.assertTrue(any(msg["offer"] == first for msg in hospital()["placement_messages"]))
            act("reject-transfer", "335791", offer=first, note="Stale.", expect=409)
            act("reject-transfer", "335791", offer=second, note="No monitoring staff.")
            self.assertEqual(hospital()["discharge_status"], "tasks_pending_from_snf_nurse")
            act("reject-transfer", "335472", offer=second, note="No bed.")
            self.assertEqual(hospital()["discharge_status"], "needs_new_discharge")
            self.assertEqual(hospital()["rejections"], [
                {"ccn": "335791", "reason": "No monitoring staff."}, {"ccn": "335472", "reason": "No bed."}])
            act("send-marketplace", offer=second, expect=400)
        self.run_marketplace(exercise)

    def test_expanded_demo_seed_and_reset(self):
        def exercise(request):
            profiles = {p["id"]: p for p in request()["profiles"]}
            self.assertEqual(set(profiles), {
                "SYN-001", "SYN-002", "SYN-003", "SYN-004", "SYN-005",
                *(f"SYN-{n}" for n in range(101, 111)),
            })
            for pid in ("SYN-001", "SYN-002"):
                self.assertEqual(profiles[pid]["discharge_status"], "needs_new_discharge")
                self.assertNotIn("marketplace", profiles[pid])
            self.assertEqual({p["discharge_status"] for p in profiles.values()}, {
                "needs_new_discharge", "tasks_pending_from_snf_nurse", "awaiting_snf_placement", "placed_in_snf",
            })
            discharge_tiers = {
                "SYN-001": 1, "SYN-002": 2, "SYN-003": 1, "SYN-004": 1, "SYN-005": 1,
                "SYN-101": 1, "SYN-102": 2, "SYN-103": 2, "SYN-104": 2, "SYN-105": 2,
                "SYN-106": 2, "SYN-107": 2, "SYN-108": 2, "SYN-109": 1, "SYN-110": 2,
            }
            for pid, p in profiles.items():
                with self.subTest(pid=pid):
                    assessment = p["assessment"]
                    self.assertEqual(assessment["limits"], [])
                    self.assertEqual(assessment["tiers"]["hospital_discharge"]["tier"], discharge_tiers[pid])
                    self.assertTrue(any(f["vector"] == "monitoring" for f in assessment["findings"]["findings"]))
            self.assertTrue(profiles["SYN-108"]["assessment"]["findings"]["findings"])
            self.assertTrue(any(f["type"] == "omission" and "atorvastatin" in f["concerns"]
                                for f in profiles["SYN-108"]["assessment"]["findings"]["findings"]))
            for pid, need in (("SYN-106", "respiratory therapy"), ("SYN-109", "stroke rehab")):
                assessment = profiles[pid]["assessment"]
                self.assertTrue(any(f["type"] == "fit" and need in f["explanation"]
                                    for f in assessment["findings"]["findings"]))
                self.assertNotIn("335472", profiles[pid]["marketplace_candidates"])
            mina_tier = profiles["SYN-110"]["assessment"]["tiers"]["hospital_discharge"]
            self.assertTrue(any("a plan for midday support has not been confirmed" in item
                                for item in mina_tier["missing"]))
            request(payload={"role": "hospital", "action": "send-marketplace", "id": "SYN-001"})
            request(payload={"role": "hospital", "action": "reset-demo"})
            self.assertEqual({p["id"]: p["discharge_status"] for p in request()["profiles"]},
                             {pid: p["discharge_status"] for pid, p in profiles.items()})
        self.run_marketplace(exercise, flow.DEMO_PATIENTS)

    @patch.dict("os.environ", {"LLM_BASE_URL": "", "JUDGE": "stub"})
    def test_short_record_fixtures_verify_and_use_only_documents_through_current_stage(self):
        for number in range(101, 111):
            pid = f"SYN-{number}"
            with self.subTest(pid=pid):
                record = flow.RECORDS[pid]
                raw = flow.read(flow.ROOT / "engine/fixtures" / f"{pid}_raw_extraction.json")
                documents = {doc["id"]: doc["text"] for doc in record["documents"]}
                self.assertEqual(set(raw["document_stages"]), set(documents))
                stages = [s["stage"] for s in record["episode"]["stages"]]
                profile = flow.create(pid, "Bundled demo packet")
                profile["assigned"] = "335791"
                for stage in flow.STAGES:
                    if profile["stage"] != stage:
                        flow.advance(profile)
                    self.assertEqual(profile["stage"], stage)
                    assessment = profile["assessment"]
                    included = stages[:stages.index(stage) + 1]
                    self.assertEqual(set(assessment["documents"]),
                                     {d for d, s in raw["document_stages"].items() if s in included})
                    self.assertIn(stage, assessment["findings"]["tiers"])
                    extraction = assessment["_extraction"]
                    self.assertEqual(extraction["rejected"], [])
                    self.assertTrue(any(f["stage"] == stage and f["kind"] == "communication"
                                        for f in extraction["facts"]))
                    self.assertEqual(len(extraction["facts"]),
                                     sum(f["document"] in assessment["documents"] for f in raw["facts"]))
                    for fact in extraction["facts"]:
                        self.assertIn(fact["document"], assessment["documents"])
                        self.assertIn(fact["quote"], documents[fact["document"]])

    @patch.dict("os.environ", {"LLM_BASE_URL": ""})
    def test_bundled_patient_without_fixture_still_gets_medication_checks(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(flow, "ROOT", Path(directory)):
            assessment = flow.view(flow.create("SYN-108", "Bundled demo packet"))["assessment"]
        self.assertEqual(assessment["tiers"], {})
        self.assertIn("not scored", " ".join(assessment["limits"]))
        self.assertTrue(all(r["tier"] is None for r in assessment["recommendations"]))
        self.assertTrue(assessment["findings"]["findings"])
        self.assertTrue(all(f["vector"] == "medication" for f in assessment["findings"]["findings"]))

    @patch.dict("os.environ", {"LLM_BASE_URL": ""})
    def test_discharge_gap_does_not_repeat_documented_medication_instructions(self):
        for pid in ("SYN-002", "SYN-004", "SYN-005"):
            with self.subTest(pid=pid):
                assessment = flow.assess(pid, "hospital_discharge")
                gap = next(f for f in assessment["findings"]["findings"]
                           if f["type"] == "communication_gap" and f["stages"] == ["hospital_discharge"])
                if pid == "SYN-005":
                    self.assertIn("medication list with change reasons", gap["missing_information"])
                else:
                    self.assertNotIn("medication list with change reasons", gap["missing_information"])
                if pid == "SYN-004":
                    self.assertNotIn("resume criteria for held medications", gap["missing_information"])

    @patch.dict("os.environ", {"LLM_BASE_URL": "https://example.test/v1"})
    def test_saved_patient_fixture_is_scoped_and_quote_verified(self):
        pid = "SYN-002"
        fixture = flow.ROOT / "engine/fixtures" / f"{pid}_raw_extraction.json"
        raw = flow.read(fixture)
        invalid = {**next(f for f in raw["facts"] if f["document"] == "DOC-05"),
                   "quote": "This quotation is not in the discharge summary."}
        raw["facts"].append(invalid)
        with (patch.object(flow, "read", return_value=raw) as read_fixture,
              patch.object(flow.extract, "extract") as live_extract):
            assessment = flow.assess(pid, "hospital_discharge")
        read_fixture.assert_called_once_with(fixture)
        live_extract.assert_not_called()
        extraction = assessment["_extraction"]
        self.assertTrue(extraction["facts"])
        self.assertEqual([fact["quote"] for fact in extraction["rejected"]], [invalid["quote"]])
        self.assertEqual(set(assessment["documents"]), {"DOC-01", "DOC-02", "DOC-03", "DOC-04", "DOC-05"})
        documents = {d["id"]: d["text"] for d in flow.RECORDS[pid]["documents"]
                     if d["id"] in assessment["documents"]}
        for fact in extraction["facts"]:
            self.assertIn(fact["quote"], documents[fact["document"]])

    def run_marketplace(self, exercise, patients=flow.ORIGINAL_PATIENTS):
        with (tempfile.TemporaryDirectory() as directory, patch.dict("os.environ", {"LLM_BASE_URL": "", "JUDGE": "stub"}),
              patch.object(flow, "DEMO_PATIENTS", patients),
              Portal(("127.0.0.1", 0), Path(directory) / "transfers.json") as server,
              patch.object(Handler, "log_message")):
            def request(path="/api/portal", payload=None, expect=200):
                with closing(http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=5)) as conn:
                    conn.request("POST" if payload is not None else "GET", path,
                                 json.dumps(payload) if payload is not None else None,
                                 {"Content-Type": "application/json"})
                    response = conn.getresponse()
                    self.assertIn(response.status, expect if isinstance(expect, tuple) else (expect,))
                    return json.loads(response.read())
            worker = threading.Thread(target=server.serve_forever)
            worker.start()
            try:
                exercise(request)
            finally:
                server.shutdown()
                worker.join()

    def test_portal_and_shared_design_assets(self):
        with tempfile.TemporaryDirectory() as directory:
            with Portal(("127.0.0.1", 0), Path(directory) / "transfers.json") as server, patch.object(Handler, "log_message"):
                worker = threading.Thread(target=server.serve_forever)
                worker.start()
                connection = http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=5)
                try:
                    connection.request("GET", "/")
                    workspace = connection.getresponse().read()
                    self.assertIn(b'href="/pitch">Pitch</a>', workspace)
                    header_logo = b'<span class="title"><img src="/enlace-logo.png" alt="Enlace"'
                    favicon = b'<link rel="icon" type="image/png" href="/enlace-icon.png">'
                    self.assertIn(header_logo, workspace)
                    self.assertIn(favicon, workspace)
                    self.assertIn(b'<span id="app-title">Placement marketplace</span>', workspace)
                    self.assertNotIn(b'<img src="/pitch.png"', workspace)
                    assets = (
                        ("design/tokens.css", "text/css"), ("design/components.css", "text/css"),
                        ("design/icons.js", "text/javascript"), ("design/finding-pills.js", "text/javascript"),
                        ("portal/portal.css", "text/css"), ("portal/hospital.css", "text/css"),
                        ("portal/snf.css", "text/css"), ("portal/portal.js", "text/javascript"),
                        ("portal/portal-ui.js", "text/javascript"), ("portal/hospital.js", "text/javascript"),
                        ("portal/snf.js", "text/javascript"),
                    )
                    for file, media in assets:
                        with self.subTest(file=file):
                            connection.request("GET", "/" + file.removeprefix("portal/"))
                            response = connection.getresponse()
                            self.assertEqual(response.status, 200)
                            self.assertEqual(response.getheader("Content-Type"), f"{media}; charset=utf-8")
                            self.assertEqual(response.read(), (Path(__file__).resolve().parents[1] / "app" / file).read_bytes())
                    connection.request("GET", "/pitch")
                    response = connection.getresponse()
                    self.assertEqual(response.status, 200)
                    self.assertEqual(response.getheader("Content-Type"), "text/html; charset=utf-8")
                    pitch = response.read()
                    self.assertIn("<title>Enlace — Pitch</title>".encode(), pitch)
                    self.assertIn(header_logo, pitch)
                    self.assertIn(favicon, pitch)
                    self.assertIn(b'<img class="wordmark" src="/enlace-logo.png" alt="Enlace"', pitch)
                    self.assertIn(b'href="/">Workspace</a>', pitch)
                    self.assertIn(b'<img src="/pitch.png"', pitch)
                    self.assertIn(b'href="/">Open live demo</a>', pitch)
                    self.assertLess(pitch.index(b'id="pitch-title"'), pitch.index(b'<img src="/pitch.png"'))
                    self.assertRegex(pitch, rb'<figure class="container card pitch-infographic">\s*<img src="/pitch.png"')
                    for filename in ("pitch.png", "enlace-logo.png", "enlace-icon.png"):
                        with self.subTest(filename=filename):
                            connection.request("GET", "/" + filename)
                            response = connection.getresponse()
                            self.assertEqual(response.status, 200)
                            self.assertEqual(response.getheader("Content-Type"), "image/png")
                            image = Path(__file__).resolve().parents[1] / "app" / "portal" / filename
                            self.assertEqual(response.read(), image.read_bytes())
                finally:
                    connection.close()
                    server.shutdown()
                    worker.join()

    def test_facility_ranking_uses_allowed_tier_when_step_down_is_blocked(self):
        stage = "hospital_discharge"
        record = flow.RECORDS["SYN-001"]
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
        packet = flow.read(flow.DATA / "patients/SYN-005/patient_record.json")
        with patch.dict(flow.RECORDS, {"SYN-005": packet}):
            self.exercise_metformin_evidence()

    def exercise_metformin_evidence(self):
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

    @patch.dict("os.environ", {"LLM_BASE_URL": "", "JUDGE": "stub"})
    def test_demo_store_keeps_one_profile_per_bundled_patient(self):
        with tempfile.TemporaryDirectory() as directory:
            store = Path(directory) / "transfers.json"
            with Portal(("127.0.0.1", 0), store) as server:
                self.assertEqual(set(server.profiles), set(flow.DEMO_PATIENTS))
                original = flow.read(store)
                self.assertEqual(server.profiles, original)
            original["SYN-002"].pop("reviews")
            original["SYN-002"]["assigned"] = "335791"
            flow.advance(original["SYN-002"])
            flow.advance(original["SYN-002"])
            original["duplicate"] = {**original["SYN-001"], "id": "duplicate"}
            original["outside-demo"] = {"id": "outside-demo", "patient_id": "SYN-999"}
            store.write_text(json.dumps(original))
            with Portal(("127.0.0.1", 0), store) as server:
                self.assertEqual(set(flow.read(store)), set(flow.DEMO_PATIENTS))
                self.assertEqual(server.profiles["SYN-002"]["reviews"], {})
                handler = Handler.__new__(Handler)
                handler.server = server
                packet = flow.read(flow.SAMPLES / "SYN-001-discharge-packet.json")
                for action in ("epic", "upload"):
                    profile, reused = handler.update({"role": "hospital", "action": action, "record": packet})
                    self.assertTrue(reused)
                    self.assertEqual(profile, original["SYN-001"])
                with self.assertRaisesRegex(ValueError, "bundled synthetic demo packet"):
                    handler.update({"role": "hospital", "action": "upload", "record": {"patient": {"id": "SYN-003"}}})
                legacy = flow.view(server.profiles["SYN-002"])["assessment"]
                self.assertTrue(legacy["followups"])
                for item in legacy["findings"]["findings"]:
                    self.assertIn(item["key"], legacy["followups"])

    def test_transfer_and_daily_documents(self):
        with (tempfile.TemporaryDirectory() as directory, patch.dict("os.environ", {"LLM_BASE_URL": ""}),
              patch.object(Portal, "load_profiles", return_value={})):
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
                self.assertEqual(flow.read(store)[profile["id"]], server.profiles[profile["id"]])

    def exercise(self, server, store):
        def request(path="/api/portal", payload=None, expect=200, headers=None):
            with_connection = http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=5)
            try:
                with_connection.request("POST" if payload is not None else "GET", path,
                                        body=json.dumps(payload) if payload is not None else None,
                                        headers={"Content-Type": "application/json", **(headers or {})})
                response = with_connection.getresponse()
                self.assertEqual(response.status, expect)
                body = response.read()
                return None if response.status == 204 and not body else json.loads(body)
            finally:
                with_connection.close()

        def act(action, role="hospital", expect=200, **fields):
            return request(payload={"action": action, "role": role, **fields}, expect=expect)

        for path in ("/api/portal", "/api/portal/epic-refresh"):
            request(path, {}, expect=415, headers={"Content-Type": "text/plain"})
            request(path, {}, expect=403, headers={"Origin": "https://other.example"})

        def assert_failed_save_preserves(action, path="/api/portal"):
            before = request(path)
            saved = flow.read(store)
            with patch.object(server, "save", side_effect=OSError("simulated disk failure")):
                self.assertEqual(action(), {"error": "Could not save the transfer. Try again."})
            self.assertEqual(request(path), before)
            self.assertEqual(flow.read(store), saved)

        request("/favicon.ico", expect=204)
        with closing(http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=5)) as connection:
            for filename, media, marker in (("tokens.css", "text/css", b"--bg-page"),
                                             ("components.css", "text/css", b".app-bar"),
                                             ("icons.js", "text/javascript", b"export function icon")):
                connection.request("GET", f"/design/{filename}")
                response = connection.getresponse()
                self.assertEqual(response.status, 200)
                self.assertEqual(response.headers.get_content_type(), media)
                self.assertIn(marker, response.read())
        self.assertEqual(request("/samples/SYN-001-discharge-packet.json"),
                         flow.read(flow.DATA / "patient_record.json"))
        self.assertEqual(request("/samples/SYN-002-discharge-packet.json"),
                         flow.read(flow.DATA / "patients/SYN-002/patient_record.json"))
        request("/samples/SYN-003-discharge-packet.json", expect=404)
        act("upload", record={"patient": {"id": "SYN-001"}}, expect=400)
        with patch.object(server, "save", side_effect=OSError("simulated disk failure")) as failed_save:
            failure = {"error": "Could not save the transfer. Try again."}
            self.assertEqual(act("epic", expect=500), failure)
            self.assertEqual(act("upload", record=flow.RECORDS["SYN-001"], expect=500), failure)
            self.assertEqual(failed_save.call_count, 2)
            self.assertEqual(request()["profiles"], [])
            self.assertFalse(store.exists())
        packet = flow.RECORDS["SYN-002"]
        self.assertEqual(packet, request("/samples/SYN-002-discharge-packet.json"))
        offline = act("upload", record=packet)
        self.assertEqual(offline["patient_id"], "SYN-002")
        self.assertEqual(offline["assessment"]["limits"], [])
        discharge_tier = offline["assessment"]["tiers"]["hospital_discharge"]
        self.assertEqual(discharge_tier["tier"], 2)
        self.assertEqual(discharge_tier["allowed_tier"], 1)
        self.assertNotIn("DOC-10", offline["assessment"]["documents"])
        self.assertTrue(all(r["tier"] == discharge_tier["allowed_tier"]
                            for r in offline["assessment"]["recommendations"]))
        self.assertEqual(act("upload", record=packet), {**offline, "already_exists": True})

        discharge = act("epic")
        pid = discharge["id"]
        self.assertNotIn("already_exists", discharge)
        self.assertIn(pid, flow.read(store))
        self.assertEqual(discharge["source"], "Simulated Epic import")
        self.assertEqual(discharge["assessment"]["tiers"]["hospital_discharge"]["tier"], 1)
        self.assertNotIn("DOC-07", discharge["assessment"]["documents"])
        self.assertNotIn("DOC-10", discharge["assessment"]["documents"])
        hold = next(r for r in discharge["assessment"]["risks"] if r["type"] == "hold_handoff")
        self.assertIsNone(hold["severity"])
        self.assertIn("The discharge record gives a restart condition", hold["explanation"])
        self.assertIn(hold["mitigation_task"], [t["key"] for t in discharge["assessment"]["findings"]["tasks"]])
        self.assertNotIn(hold["key"], [r["key"] for r in discharge["assessment"]["findings"]["findings"]])
        why = act("hospital-agent", id=pid, key=hold["key"], decision="why")
        self.assertIn("DOC-06", why["hospital_reply"])
        act("hospital-agent", id=pid, key=hold["key"], decision="adjust", expect=400)
        adjusted = act("hospital-agent", id=pid, key=hold["key"], decision="adjust", note="Confirm the restart threshold.")
        self.assertEqual(adjusted["hospital_review"][hold["key"]]["note"], "Confirm the restart threshold.")
        with closing(http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=5)) as connection:
            connection.request("POST", "/api/portal/epic-refresh", body="{}", headers={
                "Content-Type": "application/json", "Origin": f"http://127.0.0.1:{server.server_port}",
            })
            response = connection.getresponse()
            self.assertEqual(response.status, 200)
            updates = [json.loads(line) for line in response.read().splitlines()]
        self.assertEqual([e["step"] for e in updates if e.get("status") == "done"],
                         ["extraction", "medication", "interactions", "monitoring", "facility", "ranking"])
        self.assertEqual(updates[-1], {"id": pid})
        refreshed = next(p for p in request()["profiles"] if p["id"] == pid)
        synced_at = refreshed["epic_synced_at"]
        self.assertEqual(datetime.fromisoformat(synced_at).tzinfo, timezone.utc)
        self.assertEqual(flow.read(store)[pid]["epic_synced_at"], synced_at)
        options = discharge["assessment"]["recommendations"]
        self.assertEqual(len(options), 3)
        self.assertEqual((options[0]["ccn"], options[0]["top"]), ("335791", True))
        self.assertFalse(next(item for item in options if item["ccn"] == "335838")["available"])
        act("assign", id=pid, ccn="335838", expect=400)
        assert_failed_save_preserves(lambda: act("assign", id=pid, ccn="335791", expect=500))
        offer = act("assign", id=pid, ccn="335791")["receipt"]["offer"]
        item = next(r for r in discharge["assessment"]["findings"]["findings"] if r["type"] == "omission")
        check = discharge["assessment"]["followups"][item["key"]][0]["key"]
        with server.lock:
            server.profiles[pid]["completed"][check] = True
        act("review", role="snf", id=pid, facility="335791", key=item["key"], status="approved")
        act("undo-assignment", id=pid, ccn="335472", offer=offer, expect=409)
        self.assertIsNone(act("undo-assignment", id=pid, ccn="335791", offer=offer)["assigned"])
        self.assertEqual(request("/api/portal?role=snf&facility=335791")["profiles"], [])
        reassigned = act("assign", id=pid, ccn="335791")
        self.assertEqual(reassigned["completed"], {})
        self.assertEqual(reassigned["reviews"], {})
        self.assertEqual(reassigned["hospital_review"], adjusted["hospital_review"])
        new_offer = reassigned["receipt"]["offer"]
        act("undo-assignment", id=pid, ccn="335791", offer=offer, expect=409)

        repeated = act("epic")
        self.assertTrue(repeated["already_exists"])
        self.assertEqual(repeated["id"], pid)
        self.assertEqual(repeated["assigned"], "335791")
        self.assertEqual(act("upload", record=flow.RECORDS["SYN-001"]), repeated)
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
        self.assertIn("lisinopril", " ".join(opened["assessment"]["snf_guidance"]["risks"]))
        receiving_guidance = " ".join(opened["assessment"]["snf_guidance"]["risks"])
        self.assertIn("Queens Boulevard Extended Care Facility (CCN 335791)", receiving_guidance)
        self.assertNotIn("Central Queens", receiving_guidance)
        snf("advance", expect=400)
        snf("draft-call", offer=new_offer, note="Before acceptance", expect=400)
        snf("accept-transfer", offer=offer, expect=409)
        snf("accept-transfer", offer=new_offer, reason=3, expect=400)
        accepted = snf("accept-transfer", offer=new_offer, reason=" RN available. ")
        self.assertEqual(accepted["receipt"]["reason"], "RN available.")
        self.assertEqual(accepted["receipt"]["status"], "accepted")
        act("undo-assignment", id=pid, ccn="335791", offer=new_offer, expect=409)
        snf("reject-transfer", offer=new_offer, note="Late decision", expect=409)
        snf("amend-plan", offer=new_offer, note="Before call done", expect=400)
        snf("draft-call", offer=new_offer, note="  ", expect=400)
        synthesis = "Confirm ownership of the restart check."
        drafted = snf("draft-call", offer=new_offer, note=synthesis)
        script = drafted["receipt"]["script"]
        self.assertIn(synthesis, script)
        snf("finish-call", offer=new_offer, script="stale script", expect=409)
        self.assertTrue(snf("finish-call", offer=new_offer, script=script)["receipt"]["call_done"])
        amendment = "Hospital and SNF will confirm the follow-up owner."
        snf("amend-plan", offer=new_offer, note=amendment)
        hospital = next(item for item in request()["profiles"] if item["id"] == pid)
        self.assertEqual(hospital["receipt"]["amendments"], [amendment])
        handoff = next(r for r in opened["assessment"]["risks"] if r["type"] == "hold_handoff")
        self.assertEqual(handoff["hospital_note"], "Confirm the restart threshold.")
        for status in ("approved", "dismissed"):
            reviewed = snf("review", key=handoff["key"], status=status)
            self.assertEqual(reviewed["reviews"][handoff["key"]], status)

        def followups(profile, finding_type):
            assessment = profile["assessment"]
            finding = next(item for item in assessment["findings"]["findings"] if item["type"] == finding_type)
            return assessment["followups"][finding["key"]]

        omission_check = followups(opened, "omission")[0]["key"]
        tier_key = opened["assessment"]["tier_finding"]["key"]
        tier_check = opened["assessment"]["followups"][tier_key][0]["key"]
        self.assertEqual(snf("review", key=tier_key, status="approved")["reviews"][tier_key], "approved")
        assert_failed_save_preserves(lambda: snf("complete", key=omission_check, done=True, expect=500), inbox_path)
        for key in (omission_check, tier_check):
            snf("complete", key=key, done=True)
        stored = request("/api/portal?role=snf&facility=335791")["profiles"][0]["completed"]
        self.assertTrue(stored[omission_check])
        self.assertTrue(stored[tier_check])
        assert_failed_save_preserves(lambda: snf("advance", expect=500), inbox_path)
        admission = snf("advance")
        self.assertEqual(admission["stage"], "snf_admission")
        admission_handoff = next(r for r in admission["assessment"]["risks"] if r["type"] == "hold_handoff")
        self.assertNotEqual(admission_handoff["key"], handoff["key"])
        self.assertEqual(admission_handoff["hospital_note"], handoff["hospital_note"])
        self.assertFalse(any(r["hospital_note"] for r in admission["assessment"]["risks"]
                             if r["key"] != admission_handoff["key"]))
        self.assertEqual(flow.read(store)[pid]["stage"], "snf_admission")
        self.assertIn("DOC-07", admission["assessment"]["documents"])
        self.assertNotIn("DOC-10", admission["assessment"]["documents"])
        admission_check = followups(admission, "omission")[0]["key"]
        self.assertNotEqual(admission_check, omission_check)
        self.assertNotIn(omission_check, admission["completed"])
        self.assertNotIn(admission_check, admission["completed"])
        self.assertTrue(admission["completed"][tier_check])
        latest_tier = admission["assessment"]["tier_finding"]
        self.assertEqual(admission["reviews"][latest_tier["key"]], "approved")
        self.assertEqual(snf("review", key=latest_tier["key"], status="dismissed")["reviews"][tier_key], "dismissed")
        self.assertEqual(latest_tier["stages"], ["hospital_discharge"])
        self.assertTrue(latest_tier["evidence"])
        self.assertIn(tier_check, {t["key"] for t in admission["assessment"]["followups"][latest_tier["key"]]})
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

        other_id = offline["id"]
        other = act("assign", id=other_id, ccn="335791")
        def reject(note, expect=200):
            return act("reject-transfer", role="snf", id=other_id, facility="335791", expect=expect,
                       offer=other["receipt"]["offer"], note=note)
        reject("", expect=400)
        reason = "Staffing coverage could not be confirmed."
        rejected = reject(reason)
        self.assertIsNone(rejected["assigned"])
        self.assertEqual(rejected["rejections"], [{"ccn": "335791", "reason": reason}])
        self.assertNotIn("335791", {item["ccn"] for item in rejected["assessment"]["recommendations"]})
        self.assertNotIn(other_id, {item["id"] for item in request(inbox_path)["profiles"]})
        act("assign", id=other_id, ccn="335791", expect=400)
        reassigned = act("assign", id=other_id, ccn="335472")
        self.assertEqual(reassigned["assigned"], "335472")
        reassigned_guidance = " ".join(reassigned["assessment"]["snf_guidance"]["risks"])
        self.assertIn("Central Queens Rehab & Nursing Center (CCN 335472)", reassigned_guidance)
        self.assertNotIn("Queens Boulevard", reassigned_guidance)

    def test_snf_llm_plan_adaptation_quote_verification_and_fallback(self):
        profile = flow.create("SYN-001", "Simulated Epic import")
        risks = flow.portal_risks(profile)
        tasks = profile["assessment"]["findings"]["tasks"]
        central_queens = next(item for item in profile["assessment"]["recommendations"] if item["ccn"] == "335472")
        valid_ev = central_queens["evidence"][0]
        captured = {}

        def fake_chat_json(system, user, schema=None, max_tokens=2000, timeout=30):
            captured["system"] = system
            captured["payload"] = json.loads(user)
            captured["schema"] = schema
            captured["timeout"] = timeout
            return ({
                "summary": "Central Queens adapted plan for Tier 1 monitoring and phone interpreter workflow.",
                "adjustments": [{
                    "gap": "Lower adjusted RN staffing for Tier 1 cadence",
                    "proposal": "Assign a named shift RN for every 12-hour assessment and document completion.",
                    "evidence": [
                        valid_ev,
                        {"source": "DOC-99", "quote": "Fabricated quote not in source documents"},
                    ],
                }],
                "care_plan_items": [{
                    "area": "medication",
                    "action": "Confirm lisinopril restart threshold and atorvastatin reconciliation at admission.",
                    "owner": "Receiving SNF RN and prescriber",
                    "timing": "Within 24 hours of admission",
                    "evidence": [
                        valid_ev,
                        {"source": valid_ev["source"], "quote": "Altered quote"},
                    ],
                }],
                "missing_information": ["Confirm phone interpreter availability for CG-1 at intake."],
            }, "mock-snf-model")

        placement_agent._PLAN_CACHE.clear()
        with (patch.dict("os.environ", {"LLM_BASE_URL": "https://example.test/v1", "LLM_MODEL": "mock-snf-model"}),
              patch("app.portal.agents.placement_agent.llm.chat_json", side_effect=fake_chat_json) as mock_llm):
            plan = placement_agent.adapt(
                central_queens, profile=profile, risks=risks, tasks=tasks, reason="Shift RN coverage confirmed."
            )
            cached_plan = placement_agent.adapt(
                central_queens, profile=profile, risks=risks, tasks=tasks, reason="Shift RN coverage confirmed."
            )
            self.assertEqual(mock_llm.call_count, 1)
            placement_agent.adapt(
                central_queens, profile=profile, risks=risks, tasks=tasks,
                reason="Shift RN coverage confirmed.", force_refresh=True,
            )

        self.assertEqual(mock_llm.call_count, 2)
        self.assertEqual(plan, cached_plan)
        self.assertEqual(plan["status"], "draft")
        self.assertEqual(plan["source"], "llm")
        self.assertEqual(plan["model"], "mock-snf-model")
        self.assertIn("Central Queens", plan["summary"])
        # Facility CMS + synthetic attributes and hospital discharge plan were passed to the LLM.
        facility_ctx = captured["payload"]["receiving_facility"]
        self.assertEqual(facility_ctx["ccn"], "335472")
        self.assertEqual(facility_ctx["synthetic_capabilities_for_demonstration"]["interpreter_access"], "phone line only")
        self.assertIn("adjusted_rn_hours_per_resident_day", facility_ctx["cms_public_profile"])
        self.assertEqual(captured["payload"]["receiving_nurse_rationale"], "Shift RN coverage confirmed.")
        self.assertTrue(captured["payload"]["hospital_discharge_risks"])
        self.assertTrue(captured["payload"]["hospital_mitigation_tasks"])
        # Fabricated and altered quotes were stripped; verified quote was preserved.
        self.assertEqual(plan["adjustments"][0]["evidence"], [valid_ev])
        self.assertEqual(plan["care_plan_items"][0]["evidence"], [valid_ev])
        # Deterministic Spanish interpreter gap adjustment was preserved alongside LLM adjustments.
        self.assertTrue(any("CG-1 prefers Spanish" in adj["gap"] for adj in plan["adjustments"]))
        self.assertEqual(plan["missing_information"], ["Confirm phone interpreter availability for CG-1 at intake."])

        # Timeout/error falls back cleanly to deterministic adaptation without blocking the workflow.
        placement_agent._PLAN_CACHE.clear()
        with (patch.dict("os.environ", {"LLM_BASE_URL": "https://example.test/v1", "LLM_MODEL": "mock-snf-model"}),
              patch("app.portal.agents.placement_agent.llm.chat_json", side_effect=TimeoutError("timed out"))):
            fallback = placement_agent.adapt(central_queens, profile=profile, risks=risks, tasks=tasks)
        self.assertEqual(fallback["status"], "draft")
        self.assertEqual(fallback["source"], "deterministic")
        self.assertIn("fallback_reason", fallback)
        self.assertTrue(any("CG-1 prefers Spanish" in adj["gap"] for adj in fallback["adjustments"]))

        # Competing facility risks/evidence (e.g., Central Queens FAC-1) are excluded when Queens Boulevard drafts a plan.
        queens_blvd = next(item for item in profile["assessment"]["recommendations"] if item["ccn"] == "335791")
        qb_captured = {}
        def capture_qb(system, user, schema=None, max_tokens=2000, timeout=30):
            qb_captured["payload"] = json.loads(user)
            return ({"summary": "Queens Boulevard plan.", "adjustments": [], "care_plan_items": [], "missing_information": []}, "mock-snf-model")
        placement_agent._PLAN_CACHE.clear()
        with (patch.dict("os.environ", {"LLM_BASE_URL": "https://example.test/v1", "LLM_MODEL": "mock-snf-model"}),
              patch("app.portal.agents.placement_agent.llm.chat_json", side_effect=capture_qb)):
            placement_agent.adapt(queens_blvd, profile=profile, risks=risks, tasks=tasks)
        self.assertFalse(any(r["vector"] == "facility" for r in qb_captured["payload"]["hospital_discharge_risks"]))
        self.assertFalse(any("335472" in e["source"] or "Central Queens" in e["quote"]
                             for e in qb_captured["payload"]["allowed_evidence"]))

        # Receiving facility's own facility risk and hospital nurse mitigation note are preserved for that facility.
        fac_risk = next(r for r in risks if r["vector"] == "facility" and "CCN 335472" in " ".join(r["concerns"]))
        profile_with_note = {**profile, "hospital_review": {fac_risk["key"]: {"decision": "adjust", "note": "Verify Spanish phone interpreter on admission."}}}
        cq_captured = {}
        def capture_cq(system, user, schema=None, max_tokens=2000, timeout=30):
            cq_captured["payload"] = json.loads(user)
            return ({"summary": "Central Queens plan.", "adjustments": [], "care_plan_items": [], "missing_information": []}, "mock-snf-model")
        placement_agent._PLAN_CACHE.clear()
        with (patch.dict("os.environ", {"LLM_BASE_URL": "https://example.test/v1", "LLM_MODEL": "mock-snf-model"}),
              patch("app.portal.agents.placement_agent.llm.chat_json", side_effect=capture_cq)):
            placement_agent.adapt(central_queens, profile=profile_with_note, risks=risks, tasks=tasks)
        self.assertTrue(any(r["vector"] == "facility" and r["hospital_nurse_note"] == "Verify Spanish phone interpreter on admission."
                            for r in cq_captured["payload"]["hospital_discharge_risks"]))

        # Seeding demo placements never calls the remote LLM or auto-approves unreviewed LLM plans.
        with (tempfile.TemporaryDirectory() as directory,
              patch.dict("os.environ", {"LLM_BASE_URL": "https://example.test/v1", "LLM_MODEL": "mock-snf-model"}),
              patch("app.portal.agents.placement_agent.llm.chat_json", side_effect=AssertionError("LLM called during seed"))):
            with Portal(("127.0.0.1", 0), Path(directory) / "transfers.json") as seeded_server:
                self.assertTrue(seeded_server.profiles)

        # Remote LLM plan drafting does not hold the portal lock or stall concurrent inbox loads.
        def check_nonblocking(request):
            sent = request(payload={"action": "send-marketplace", "id": "SYN-001", "role": "hospital"})
            offer = sent["marketplace"]["offer"]
            started = threading.Event()
            release = threading.Event()

            def slow_adapt(*args, **kwargs):
                started.set()
                release.wait(timeout=5)
                return {"status": "draft", "source": "llm", "model": "mock-snf-model",
                        "summary": "Async drafted plan.", "adjustments": [], "care_plan_items": [],
                        "missing_information": []}

            with patch("app.portal.server.placement_agent.adapt", side_effect=slow_adapt):
                with ThreadPoolExecutor(max_workers=2) as pool:
                    fut = pool.submit(request, payload={"action": "accept-transfer", "id": "SYN-001", "role": "snf",
                                                        "facility": "335791", "offer": offer, "reason": "RN ready."})
                    self.assertTrue(started.wait(timeout=5))
                    # Must complete immediately without waiting for release.
                    inbox = request("/api/portal?role=snf&facility=335472")
                    self.assertEqual(len(inbox["profiles"]), 1)
                    release.set()
                    accepted = fut.result(timeout=5)
            self.assertEqual(accepted["receipt"]["plan"]["summary"], "Async drafted plan.")

            # If a hospital nurse updates a mitigation note while drafting, the stale draft is rejected (409).
            started.clear()
            release.clear()
            hold = next(r for r in sent["assessment"]["risks"] if r["type"] == "hold_handoff")
            with patch("app.portal.server.placement_agent.adapt", side_effect=slow_adapt):
                with ThreadPoolExecutor(max_workers=2) as pool:
                    fut = pool.submit(request, payload={"action": "accept-transfer", "id": "SYN-001", "role": "snf",
                                                        "facility": "335472", "offer": offer, "reason": "RN ready."},
                                      expect=409)
                    self.assertTrue(started.wait(timeout=5))
                    request(payload={"action": "hospital-agent", "id": "SYN-001", "role": "hospital",
                                     "key": hold["key"], "decision": "adjust", "note": "Updated BP threshold."})
                    release.set()
                    stale = fut.result(timeout=5)
            self.assertIn("changed while drafting", stale["error"])

        self.run_marketplace(check_nonblocking)

    def test_snf_two_step_draft_review_and_send_to_hospital(self):
        def exercise(request):
            sent = request(payload={"action": "send-marketplace", "id": "SYN-001", "role": "hospital"})
            offer = sent["marketplace"]["offer"]
            calls = []

            def fake_adapt(match, **kwargs):
                calls.append(match["ccn"])
                return {
                    "status": "draft",
                    "source": "llm",
                    "model": "mock-snf-model",
                    "summary": f"Adapted plan for {match['name']}.",
                    "adjustments": [],
                    "care_plan_items": [{
                        "area": "monitoring",
                        "action": "Assign RN for q12h Tier 1 checks.",
                        "owner": "Receiving SNF RN",
                        "timing": "Every 12 hours",
                        "evidence": [],
                    }],
                    "missing_information": ["Confirm family phone interpreter on admission."],
                }

            with patch("app.portal.server.placement_agent.adapt", side_effect=fake_adapt):
                drafted = request(payload={"action": "draft-plan", "id": "SYN-001", "role": "snf",
                                           "facility": "335472", "offer": offer, "reason": "RN assigned."})
                self.assertEqual(drafted["receipt"]["status"], "pending")
                self.assertEqual(drafted["receipt"]["draft_plan"]["source"], "llm")
                # Hospital does not see provisional draft or SNF-private draft fields while SNF is still reviewing.
                hospital_before = next(p for p in request()["profiles"] if p["id"] == "SYN-001")
                self.assertEqual(hospital_before["discharge_status"], "tasks_pending_from_snf_nurse")
                hospital_offer = hospital_before["marketplace"]["offers"]["335472"]
                self.assertEqual(hospital_offer["status"], "pending")
                for private_key in ("draft_plan", "draft_reason", "draft_context_version", "draft_id"):
                    self.assertNotIn(private_key, hospital_offer)

                # Discarding clears the draft and prevents use_draft send.
                discarded = request(payload={"action": "discard-draft", "id": "SYN-001", "role": "snf",
                                             "facility": "335472", "offer": offer})
                self.assertNotIn("draft_plan", discarded["receipt"])
                request(payload={"action": "accept-transfer", "id": "SYN-001", "role": "snf",
                                 "facility": "335472", "offer": offer, "use_draft": True}, expect=409)

                # Regenerate draft, verify stale draft_id is rejected, then send reviewed draft without calling LLM again.
                second = request(payload={"action": "draft-plan", "id": "SYN-001", "role": "snf",
                                          "facility": "335472", "offer": offer, "reason": "RN assigned."})
                self.assertEqual(len(calls), 2)
                third = request(payload={"action": "draft-plan", "id": "SYN-001", "role": "snf",
                                         "facility": "335472", "offer": offer, "reason": "Updated shift plan.",
                                         "regenerate": True})
                self.assertNotEqual(second["receipt"]["draft_id"], third["receipt"]["draft_id"])
                request(payload={"action": "accept-transfer", "id": "SYN-001", "role": "snf",
                                 "facility": "335472", "offer": offer, "reason": "Stale tab send.",
                                 "use_draft": True, "draft_id": second["receipt"]["draft_id"]}, expect=409)
                pushed = request(payload={"action": "accept-transfer", "id": "SYN-001", "role": "snf",
                                          "facility": "335472", "offer": offer, "reason": "Confirmed by charge RN.",
                                          "use_draft": True, "draft_id": third["receipt"]["draft_id"]})
                self.assertEqual(len(calls), 3)
                self.assertEqual(pushed["receipt"]["status"], "provisional")
                self.assertNotIn("draft_plan", pushed["receipt"])
                self.assertTrue(pushed["receipt"]["plan"]["snf_reviewed"])
                self.assertEqual(pushed["receipt"]["plan"]["snf_note"], "Confirmed by charge RN.")

                # Hospital now sees the provisional plan and can approve it.
                hospital_after = next(p for p in request()["profiles"] if p["id"] == "SYN-001")
                self.assertEqual(hospital_after["discharge_status"], "awaiting_snf_placement")
                approved = request(payload={"action": "approve-plan", "id": "SYN-001", "role": "hospital",
                                            "ccn": "335472", "offer": offer})
                self.assertEqual(approved["discharge_status"], "placed_in_snf")
                self.assertEqual(approved["receipt"]["plan"]["status"], "approved")

        self.run_marketplace(exercise)

    def test_plan_change_cites_monitoring_limit_without_staffing_quotes(self):
        profile = flow.create("SYN-001", "Test")
        Handler.update_marketplace(profile, "send-marketplace", {})
        ccn = "335791"
        match = next(item for item in profile["assessment"]["recommendations"] if item["ccn"] == ccn)
        self.assertFalse(match["evidence"])
        plan = placement_agent.adapt(match, profile=profile, use_llm=False, snf_profile={"max_monitoring_tier": 2})
        profile["marketplace"]["offers"][ccn].update(status="provisional", plan=plan)
        update = next(item for item in flow.view(profile)["next_actions"] if item["kind"] == "update_plan")
        self.assertEqual(update["evidence"], [{"source": "SNF-managed facility profile, CCN 335791",
                                               "quote": "max_monitoring_tier: 2"}])
        plan["adjustments"][0]["evidence"] = []
        update = next(item for item in flow.view(profile)["next_actions"] if item["kind"] == "update_plan")
        self.assertEqual(update["evidence"], [])
        self.assertIn("Source evidence for this adjustment is missing.", update["reason"])

    def test_model_plan_change_only_keeps_verified_evidence_from_matching_gap(self):
        profile = flow.create("SYN-001", "Test")
        Handler.update_marketplace(profile, "send-marketplace", {})
        ccn = "335791"
        match = next(item for item in profile["assessment"]["recommendations"] if item["ccn"] == ccn)
        snf_profile = {"max_monitoring_tier": 2}
        deterministic = placement_agent.adapt(match, profile=profile, use_llm=False, snf_profile=snf_profile)
        gap = deterministic["adjustments"][0]
        self.assertTrue(gap["evidence"])
        citation = {"source": "SNF-managed facility profile, CCN 335791", "quote": "max_monitoring_tier: 2"}
        self.assertIn(citation, gap["evidence"])
        fabricated = {"source": citation["source"], "quote": "max_monitoring_tier: 1"}
        cases = (
            (gap["proposal"], [citation], [citation]),
            ("Request a transfer to the night-shift unit.", [], []),
            ("Request a transfer to the night-shift unit.", [fabricated], []),
        )
        for proposal, cited, expected in cases:
            with self.subTest(cited=cited):
                raw = {"adjustments": [{"gap": gap["gap"], "proposal": proposal, "evidence": cited}]}
                with (patch.dict("os.environ", {"LLM_BASE_URL": "https://example.test/v1"}),
                      patch.object(placement_agent.llm, "chat_json", return_value=(raw, "mock-snf-model")) as mock_llm):
                    plan = placement_agent.adapt(match, profile=profile, snf_profile=snf_profile, force_refresh=True)
                self.assertIn(citation, json.loads(mock_llm.call_args.args[1])["allowed_evidence"])
                self.assertEqual(plan["source"], "llm")
                self.assertEqual(plan["adjustments"][0]["evidence"], expected)
                profile["marketplace"]["offers"][ccn].update(status="provisional", plan=plan)
                update = next(item for item in flow.view(profile)["next_actions"] if item["kind"] == "update_plan")
                self.assertEqual(update["evidence"], expected)
                self.assertEqual(update["reason"], proposal if expected else
                                 f"{proposal} Source evidence for this adjustment is missing.")

    def test_snf_managed_profile_and_case_mix_evaluation(self):
        # Real CMS Case-Mix Ratio (reported / adjusted nurse hours) distinguishes facility acuity profiles.
        cq = flow.facilities.facility("335472")
        qb = flow.facilities.facility("335791")
        self.assertEqual(cq["cms_case_mix_ratio"], 1.04)
        self.assertEqual(qb["cms_case_mix_ratio"], 1.32)
        bench = flow.facilities.benchmarks()["metro"]
        self.assertIn("case_mix_ratio_median", bench)
        self.assertIn("case_mix_ratio_p75", bench)

        def exercise(request):
            sent = request(payload={"action": "send-marketplace", "id": "SYN-001", "role": "hospital"})
            offer = sent["marketplace"]["offer"]
            snf_inbox = request("/api/portal?role=snf&facility=335472")
            self.assertEqual(snf_inbox["snf_profile"]["cms_case_mix_ratio"], 1.04)
            self.assertEqual(snf_inbox["snf_profile"]["max_monitoring_tier"], 2)

            # Central Queens (target Tier 2+, CMI 1.04) drafting for Tier 1 SYN-001 yields stretch fit + acuity/pharmacy alterations.
            draft1 = request(payload={"action": "draft-plan", "id": "SYN-001", "role": "snf",
                                      "facility": "335472", "offer": offer, "reason": "Evaluating CMI fit."})
            cmi1 = draft1["receipt"]["draft_plan"]["case_mix_assessment"]
            self.assertEqual(cmi1["fit_level"], "stretch")
            self.assertEqual(cmi1["facility_cms_cmi_ratio"], 1.04)
            gaps1 = [adj["gap"] for adj in draft1["receipt"]["draft_plan"]["adjustments"]]
            self.assertTrue(any("Case Mix / acuity gap" in g for g in gaps1))

            # Queens Boulevard (target Tier 1, CMI 1.32) drafting for Tier 1 SYN-001 yields strong fit.
            qb_draft = request(payload={"action": "draft-plan", "id": "SYN-001", "role": "snf",
                                        "facility": "335791", "offer": offer, "reason": "Routine Tier 1 unit."})
            self.assertEqual(qb_draft["receipt"]["draft_plan"]["case_mix_assessment"]["fit_level"], "strong")
            self.assertEqual(qb_draft["receipt"]["draft_plan"]["case_mix_assessment"]["facility_cms_cmi_ratio"], 1.32)

            # Updating Central Queens's SNF-managed profile persists and updates subsequent draft evaluations.
            saved = request(payload={
                "action": "save-snf-profile",
                "role": "snf",
                "facility": "335472",
                "profile": {
                    "target_cmi_band": "Expanded Tier 1 pilot (CMI up to 1.25)",
                    "max_monitoring_tier": 1,
                    "rn_to_patient_ratio": "1:12 day / 1:18 night",
                    "pharmacy_turnaround": "Same-day pharmacy + 24/7 IV starter kit",
                    "lab_draw_cadence": "Daily AM phlebotomy",
                    "rehab_capacity": "PT/OT 6 days/week, 90 min/day",
                    "care_plan_preferences": "Dedicated Tier 1 float RN assigned for complex admissions.",
                },
            })
            self.assertEqual(saved["snf_profile"]["max_monitoring_tier"], 1)
            # Sending the pre-update draft is rejected because facility capabilities changed since drafting.
            request(payload={"action": "accept-transfer", "id": "SYN-001", "role": "snf",
                             "facility": "335472", "offer": offer, "reason": "Sending stale draft.",
                             "use_draft": True, "draft_id": draft1["receipt"]["draft_id"]}, expect=409)
            draft2 = request(payload={"action": "draft-plan", "id": "SYN-001", "role": "snf",
                                      "facility": "335472", "offer": offer, "reason": "After profile update.",
                                      "regenerate": True})
            cmi2 = draft2["receipt"]["draft_plan"]["case_mix_assessment"]
            self.assertEqual(cmi2["max_monitoring_tier"], 1)
            # Still conditional because CMS RN staffing fit flags remain on 335472.
            self.assertEqual(cmi2["fit_level"], "conditional")
            self.assertEqual(cmi2["target_cmi_band"], "Expanded Tier 1 pilot (CMI up to 1.25)")

        self.run_marketplace(exercise)
