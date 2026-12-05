import unittest

from engine import extract, rules_engine as rules


class MonitoringTest(unittest.TestCase):
    def setUp(self):
        self.stages = [
            {"stage": "hospital_discharge", "date": "2026-11-01T10:00"},
            {"stage": "snf_admission", "date": "2026-11-01T12:00"},
            {"stage": "snf_day4", "date": "2026-11-05T12:00"},
        ]
        self.record = {"patient": {"id": "SYN-RULES", "caregivers": [
            {"id": "CG-1", "name": "Caregiver", "relationship": "daughter", "phone": "555-0100",
             "preferred_language": "Spanish"},
        ]}, "episode": {"stages": self.stages}, "documents": []}
        self.facts = []
        self.document_stages = {}

    def fact(self, stage, kind, quote, doc_type="note", **values):
        dates = {s["stage"]: s["date"] for s in self.stages}
        doc = f"DOC-{len(self.facts):02d}"
        self.record["documents"].append({"id": doc, "type": doc_type, "date": dates[stage][:10], "text": quote})
        self.facts.append({"document": doc, "kind": kind, "quote": quote, **values})
        self.document_stages[doc] = stage

    def compute(self, meds=()):
        _, cleaned, rejected = extract.clean_facts(self.record, {"facts": self.facts,
                                                                 "document_stages": self.document_stages})
        self.assertEqual(rejected, [])
        ctx = rules.Context(self.record, {"facts": cleaned})
        tiers = {s: rules.score_tier(ctx, s) for s in ctx.scored_stages()}
        comms = rules.communication_findings(ctx, tiers, meds)
        return ctx, tiers, {f["stages"][0]: f for f in comms}

    def test_empty_facts_is_unscored_and_stable_vitals_allow_tier_three(self):
        self.assertTrue(all(t["tier"] is None for t in self.compute()[1].values()))
        self.fact("hospital_discharge", "monitoring", "Vitals stable", factor="vitals", level="stable")
        self.assertEqual(self.compute()[1]["hospital_discharge"]["tier"], 3)

    def test_tier_thresholds(self):
        cases = [
            ("monitoring", {"factor": "mobility", "level": "moderate_assist"}, 1),
            ("monitoring", {"factor": "wound", "level": "complex"}, 1),
            ("monitoring", {"factor": "stairs", "level": "assisted"}, 2),
            ("monitoring", {"factor": "cognition", "level": "resolved_delirium"}, 2),
            ("medication", {"drug": "glipizide", "action": "continue"}, 2),
        ]
        cases += [("measure", {"metric": metric, "number": number, "event_time": "2026-11-01T09:00"}, want)
                  for metric, number, want in (("four_at", 4, 1), ("cam_positive", 1, 1),
                                               ("systolic_bp", 89, 1), ("systolic_bp", 180, 1),
                                               ("spo2_rest", 87, 1), ("spo2_exertion", 85, 1),
                                               ("vasopressor", 1, 1), ("new_continuous_oxygen", 1, 1),
                                               ("hospital_score", 7, 2), ("hospital_score", 6, None))]
        for kind, values, expected in cases:
            with self.subTest(kind=kind, values=values):
                self.setUp()
                self.fact("hospital_discharge", kind, "Documented finding", **values)
                self.assertEqual(self.compute()[1]["hospital_discharge"]["tier"], expected)

    def test_continuous_oxygen_persists_until_explicitly_discontinued(self):
        self.fact("hospital_discharge", "measure", "Start continuous oxygen", metric="new_continuous_oxygen", number=1)
        self.fact("snf_admission", "monitoring", "Vitals stable on oxygen", factor="vitals", level="stable")
        self.assertEqual(self.compute()[1]["snf_day4"]["tier"], 1)
        self.fact("snf_day4", "measure", "Continuous oxygen discontinued",
                  metric="continuous_oxygen_discontinued", number=1)
        self.assertEqual(self.compute()[1]["snf_day4"]["tier"], 3)

    def test_handoff_checks_source_and_transfer_notification(self):
        for item, label in rules._HANDOFF_ITEMS.items():
            self.fact("hospital_discharge", "handoff", label,
                      doc_type="note" if item == "caregiver_contact" else "discharge summary", handoff_item=item)
        self.fact("hospital_discharge", "communication", "Caregiver told about transfer through qualified interpreter",
                  **{"with": ["CG-1"], "transfer_notification": True, "interpreter": "qualified"})
        flag = self.compute()[2]["hospital_discharge"]
        self.assertEqual(flag["rule_ids"], ["C-1"])
        self.assertEqual(flag["missing_information"], ["caregiver contact"])
        del self.record["patient"]["caregivers"][0]["phone"]
        self.assertIn("C-2", self.compute()[2]["hospital_discharge"]["rule_ids"])

    def test_risky_new_order_requires_teach_back(self):
        stage = "hospital_discharge"
        self.fact(stage, "medication", "Start warfarin", drug="warfarin", action="new")
        self.assertIn("C-3", self.compute()[2][stage]["rule_ids"])
        self.fact(stage, "communication", "Patient taught back the warfarin instructions",
                  **{"with": ["patient"], "teach_back": True, "topics": ["warfarin"]})
        self.assertNotIn("C-3", self.compute()[2].get(stage, {}).get("rule_ids", []))

    def test_c4_date_only_is_unverifiable_but_timed_update_counts(self):
        stage = "snf_admission"
        self.fact(stage, "change", "Fall with injury at 10:00", category="fall_with_injury",
                  description="fall with injury", event_time="2026-11-01T10:00")
        self.fact(stage, "communication", "Patient informed of fall at 11:00",
                  **{"with": ["patient"], "topics": ["fall"]})
        flag = self.compute()[2][stage]
        self.assertEqual(flag["severity"], "high")
        self.assertIn("C-4", flag["rule_ids"])
        self.assertIn("unverifiable", flag["explanation"])
        self.facts[-1]["event_time"] = "2026-11-01T11:00"
        self.assertNotIn("C-4", self.compute()[2].get(stage, {}).get("rule_ids", []))

    def test_c4_low_blood_sugar_requires_matching_notification(self):
        stage = "snf_day4"
        quote = "Fingerstick glucose 66 yesterday at 05:30; treated with juice."
        self.fact(stage, "change", quote, category="hypoglycemia",
                  description="low blood sugar", event_time="2026-11-04T05:30")
        self.fact(stage, "communication", "Patient updated about high blood sugar",
                  **{"with": ["patient"], "topics": ["high blood sugar"], "event_time": "2026-11-04T09:00"})
        flag = self.compute()[2][stage]
        self.assertIn("C-4", flag["rule_ids"])
        self.assertEqual(flag["severity"], "medium")
        self.assertIn(quote, [e["quote"] for e in flag["evidence"]])
        self.fact(stage, "communication", "Reviewed signs of hypoglycemia and how to treat it.",
                  **{"with": ["patient"], "topics": ["hypoglycemia"], "event_time": "2026-11-04T09:15"})
        self.fact(stage, "communication", "Patient updated about hypoglycemia on Nov. 4 at 03:30.",
                  **{"with": ["patient"], "topics": ["hypoglycemia"], "event_time": "2026-11-04T09:30",
                     "notified_event_time": "2026-11-04T03:30"})
        self.assertIn("C-4", self.compute()[2][stage]["rule_ids"])
        self.fact(stage, "communication", "Patient updated about hypoglycemia on Nov. 4 at 05:30.",
                  **{"with": ["patient"], "topics": ["hypoglycemia"], "event_time": "2026-11-04T10:00",
                     "notified_event_time": "2026-11-04T05:30"})
        self.assertNotIn("C-4", self.compute()[2].get(stage, {}).get("rule_ids", []))

    def test_c4_hypoglycemia_notification_matches_episode_to_the_minute(self):
        stage = "snf_day4"
        for episode, reference, update, as_of in (
            ("2026-11-04T05:30:30.123", "2026-11-04T05:30", "2026-11-04T10:00", "2026-11-05T12:00"),
            ("2026-11-04T05:30:30-05:00", "2026-11-04T10:30Z", "2026-11-04T15:00Z", "2026-11-05T17:00Z"),
        ):
            with self.subTest(episode=episode, reference=reference):
                self.setUp()
                self.stages[-1]["date"] = as_of
                self.fact(stage, "change", "Fingerstick glucose 66 at 05:30:30 yesterday; treated with juice.",
                          category="hypoglycemia", description="low blood sugar", event_time=episode)
                self.assertIn("C-4", self.compute()[2][stage]["rule_ids"])
                self.fact(stage, "communication", "Patient updated about yesterday's 05:30 hypoglycemia.",
                          **{"with": ["patient"], "topics": ["hypoglycemia"], "event_time": update,
                             "notified_event_time": reference})
                self.assertNotIn("C-4", self.compute()[2].get(stage, {}).get("rule_ids", []))

    def test_c4_two_high_readings_wait_until_notification_window_expires(self):
        stage = "snf_admission"
        self.fact(stage, "measure", "SBP 150 at 10:00", metric="systolic_bp", number=150,
                  event_time="2026-11-01T10:00")
        self.assertFalse(any("C-4" in f["rule_ids"] for f in self.compute()[2].values()))
        self.fact(stage, "measure", "SBP 152 at 11:00", metric="systolic_bp", number=152,
                  event_time="2026-11-01T11:00")
        self.assertIn("C-4", self.compute()[2]["snf_day4"]["rule_ids"])
        self.stages[-1]["date"] = "2026-11-02T09:00"
        self.fact("snf_day4", "communication", "Patient informed of blood pressure at 08:00",
                  event_time="2026-11-02T08:00", **{"with": ["patient"], "topics": ["blood pressure"]})
        self.assertEqual(self.compute()[2], {})

    def test_c5_c6_and_c7(self):
        admit, followup = "snf_admission", "snf_day4"
        self.fact(admit, "communication", "Daughter called with family interpreting",
                  interpreter="family", **{"with": ["CG-1"], "event_time": "2026-11-01T12:00"})
        self.fact(followup, "communication", "Patient updated", **{"with": ["patient"]})
        meds = [{"type": "interaction", "severity": "high", "stages": [followup], "concerns": ["warfarin"],
                 "evidence": [{"source": "DOC-01", "quote": "Patient updated"}]}]
        _, _, flags = self.compute(meds)
        self.assertEqual(flags[admit]["rule_ids"], ["C-6"])
        self.assertEqual(flags[followup]["rule_ids"], ["C-5", "C-7"])
        self.assertEqual(flags[followup]["severity"], "low")
        self.facts[0]["interpreter"] = "qualified"
        self.fact(followup, "sbar", "SBAR about warfarin sent to PCP", recipient="pcp", topics=["warfarin"])
        _, _, flags = self.compute(meds)
        self.assertNotIn(admit, flags)
        self.assertEqual(flags[followup]["rule_ids"], ["C-5"])

    def test_gates_hold_tier_one_until_supervision_and_open_flags_resolved(self):
        discharge, admission, followup = (s["stage"] for s in self.stages)
        self.fact(discharge, "monitoring", "Needs assist of 2", factor="mobility", level="dependent")
        self.fact(admission, "monitoring", "Minimal assist", factor="mobility", level="assisted")
        self.fact(followup, "caregiver_supervision", "Caregiver can supervise", status="confirmed")
        ctx, tiers, _ = self.compute()
        comm = {"id": "COM-TEST", "stages": [admission], "severity": "medium", "review_status": "pending"}
        rules.apply_gates(ctx, tiers, [comm])
        self.assertEqual((tiers[admission]["calculated_tier"], tiers[admission]["allowed_tier"]), (2, 1))
        self.assertEqual(tiers[admission]["blocked_by"], ["G-1", "COM-TEST"])
        self.assertEqual(tiers[followup]["blocked_by"], ["COM-TEST"])
        rules.apply_gates(ctx, tiers, [{**comm, "review_status": "resolved"}])
        self.assertEqual(tiers[followup]["allowed_tier"], 2)
