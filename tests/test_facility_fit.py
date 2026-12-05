import unittest
from copy import deepcopy
from unittest.mock import patch

from app.portal import flow
from engine import facilities, rules_engine


STAGE = "hospital_discharge"
CCN = "335472"
WORSE = "Worse than the National Rate"


class FacilityFitTest(unittest.TestCase):
    def setUp(self):
        self.record = {"patient": {"id": "SYN-001"}, "episode": {"stages": [
            {"stage": STAGE, "planned_facility": {"ccn": CCN}},
        ]}}
        self.extraction = {"facts": []}
        self.tiers = {STAGE: {"tier": 1}}
        self.facility = deepcopy(facilities.facility(CCN))
        self.facility["cms"].update(adjusted_rn_staffing_hours_per_resident_per_day="1.0",
                                    qrp_dtc_vs_national="", qrp_ppr_vs_national="", qrp_hai_vs_national="")

    def findings(self):
        ctx = rules_engine.Context(self.record, self.extraction)
        with patch.object(facilities, "facility", return_value=self.facility):
            return rules_engine.facility_findings(ctx, self.tiers)

    def test_ordinary_flags_roll_up(self):
        self.assertEqual(self.findings()[0], [])
        self.facility["cms"]["qrp_dtc_vs_national"] = WORSE
        findings, evaluated = self.findings()
        self.assertEqual(findings[0]["severity"], "medium")
        self.assertEqual(len(evaluated[0]["fit"]), 1)
        self.record["patient"]["caregivers"] = [{"id": "CG-1", "preferred_language": "Spanish"}]
        findings, evaluated = self.findings()
        self.assertEqual(findings[0]["severity"], "high")
        self.assertEqual(len(evaluated[0]["other"]), 1)
        self.assertFalse(evaluated[0]["hard"])

    def test_ppr_worse_alone_is_high(self):
        self.facility["cms"].update(qrp_ppr_vs_national=WORSE, qrp_ppr_rsrr_pct="20.1")
        findings, evaluated = self.findings()
        self.assertEqual(findings[0]["severity"], "high")
        self.assertIn("potentially preventable readmissions", evaluated[0]["hard"][0])
        self.assertFalse(evaluated[0]["fit"] or evaluated[0]["other"])

    def test_required_capability_y_n_and_blank(self):
        self.extraction["facts"] = [{"stage": STAGE, "kind": "care_need", "need": "iv_therapy",
                                     "document": "DOC-1", "date": "2026-12-04", "quote": "IV therapy needed"}]
        self.addCleanup(facilities._caps.cache_clear)
        for value, parsed in [("Y", True), ("N", False), ("", None)]:
            with self.subTest(value=value):
                row = {"ccn": CCN, "staff_languages": "English", "iv_therapy": value}
                facilities._caps.cache_clear()
                with patch.object(facilities.csv, "DictReader", return_value=[row]):
                    self.facility["synthetic_capabilities"] = facilities._caps()[CCN]
                self.assertIs(self.facility["synthetic_capabilities"]["iv_therapy"], parsed)
                findings, evaluated = self.findings()
                if value == "N":
                    self.assertEqual(findings[0]["severity"], "high")
                    self.assertIn("no iv therapy", evaluated[0]["hard"][0])
                    self.assertIn("iv_therapy: N", [e["quote"] for e in findings[0]["evidence"]])
                else:
                    self.assertEqual(findings, [])

    def test_hai_is_info_only(self):
        self.facility["cms"].update(qrp_hai_vs_national=WORSE, qrp_hai_rs_rate_pct="15.0")
        findings, evaluated = self.findings()
        self.assertEqual(findings, [])
        self.assertEqual(evaluated[0]["context"]["hai_pct"], "15.0")
        self.assertEqual(evaluated[0]["context"]["hai_vs_national"], WORSE)
        self.assertEqual(evaluated[0]["periods"]["qrp_hai"], facilities.PERIODS["qrp_hai"])
        self.facility["cms"]["qrp_dtc_vs_national"] = WORSE
        self.assertEqual(self.findings()[0][0]["severity"], "medium")

    def test_unknown_planned_ccn_is_unscored_and_not_ranked(self):
        unknown = "999999"
        self.record["episode"]["stages"][0]["planned_facility"]["ccn"] = unknown
        ctx = rules_engine.Context(self.record, self.extraction)
        findings, evaluated = rules_engine.facility_findings(ctx, self.tiers)
        self.assertEqual(findings, [])
        self.assertEqual((evaluated[0]["ccn"], evaluated[0]["role"]), (unknown, "planned"))
        self.assertEqual(evaluated[0]["context"]["assessment_status"], "unscored")
        self.assertEqual(rules_engine.rank_facilities(ctx, 1, STAGE, ccns=[unknown]), [])

    def test_sff_exclusion_and_shared_cli_portal_order(self):
        sff = "335744"
        ctx = rules_engine.Context(self.record, self.extraction)
        excluded = rules_engine.evaluate_facility(ctx, sff, 1, STAGE)
        self.assertEqual(excluded["context"]["assessment_status"], "excluded")
        self.assertIn("CMS special focus status: SFF", excluded["hard"])

        candidates = ["335838", sff, CCN, "335791"]
        with patch.object(facilities, "DEMO_CCNS", candidates):
            portal = flow.rank(self.record, self.extraction, {"tiers": self.tiers}, STAGE)
            cli = rules_engine.facility_alternatives(ctx, 1, STAGE, exclude={CCN})
        self.assertEqual([item["ccn"] for item in portal], ["335791", CCN, "335838"])
        self.assertEqual([item["ccn"] for item in cli], ["335791", "335838"])
        self.assertTrue(portal[0]["top"])
        self.assertFalse(portal[-1]["available"])
