import csv
import unittest
from copy import deepcopy
from unittest.mock import patch

from app.portal import flow, personas
from engine import facilities, rules_engine


def parameters(persona):
    return {item["key"]: item for item in persona["parameters"]}


class PersonasTest(unittest.TestCase):
    def test_patient_persona_uses_verified_chart_and_preserves_missing(self):
        profile = flow.create("SYN-001", "Test")
        patient = parameters(flow.persona_view(profile)["patient"])
        self.assertEqual(patient["tier"]["value"], profile["assessment"]["findings"]["tiers"][profile["stage"]]["tier"])
        self.assertIn("DOC-05", patient["tier"]["evidence"])
        self.assertEqual(patient["mobility"]["value"], "dependent")
        self.assertEqual(patient["mobility"]["evidence"][0]["quote"], "Unable to ambulate today")
        self.assertEqual(patient["needed_programs"]["value"], ["Wound care"])
        self.assertIn("enoxaparin", patient["high_alert_medications"]["value"])
        record = flow.RECORDS["SYN-001"]["patient"]
        self.assertEqual(patient["home_area"]["value"], record["home_area"])
        self.assertEqual(patient["caregiver_language"]["value"], record["caregivers"][0]["preferred_language"])
        self.assertEqual(patient["caregiver_supervision"]["effect"], "gate")
        self.assertEqual(patient["caregiver_supervision"]["status"], "missing")
        self.assertIsNone(patient["caregiver_supervision"]["value"])

    def test_snf_values_are_csv_backed_and_rules_are_reused(self):
        with facilities.CMS_CSV.open() as file:
            cms = {r["cms_certification_number_ccn"]: r for r in csv.DictReader(file)}
        with facilities.CAP_CSV.open() as file:
            caps = {r["ccn"]: r for r in csv.DictReader(file)}
        for ccn in facilities.DEMO_CCNS:
            with self.subTest(ccn=ccn):
                snf = parameters(personas.snf_persona(ccn))
                staffing = snf["adjusted_rn_hours"]
                self.assertEqual(staffing["value"], float(cms[ccn][staffing["field"]]))
                self.assertIn(cms[ccn]["processing_date"], staffing["period"])
                outcome = snf["discharge_to_community"]
                self.assertEqual(outcome["value"], float(cms[ccn][outcome["field"]]))
                self.assertEqual(outcome["comparison"], cms[ccn]["qrp_dtc_vs_national"])
                beds = snf["beds_open_today"]
                raw = caps[ccn]["beds_open_today"]
                self.assertEqual(beds["value"], int(raw) if raw else None)
                self.assertEqual(beds["disclosure"], "Synthetic, for demonstration")
                self.assertEqual(snf["overall_rating"]["rule"]["at_or_below"],
                                 rules_engine.RULES["facility"]["hard_flags"]["overall_rating_at_or_below"])
                self.assertEqual(staffing["rule"]["tier_1_below_metro_percentile"],
                                 rules_engine.RULES["facility"]["tier1_fit_flags"]["adjusted_rn_hours_below_metro_percentile"])

    def test_blank_capability_remains_missing_and_zero_is_preserved(self):
        snf = deepcopy(facilities.facility("335838"))
        if snf["synthetic_capabilities"]["beds_open_today"] == 0:
            self.assertEqual(parameters(personas.snf_persona("335838"))["beds_open_today"]["value"], 0)
        snf["synthetic_capabilities"]["interpreter_access"] = ""
        with patch.object(facilities, "facility", return_value=snf):
            item = parameters(personas.snf_persona("335838"))["interpreter_access"]
        self.assertIsNone(item["value"])
        self.assertEqual(item["status"], "missing")

    def test_team_waiver_reads_rules_only(self):
        hospital = parameters(personas.hospital_persona("SYN-001"))
        rule = rules_engine.RULES["facility"].get("team_waiver")
        self.assertEqual(hospital["qualified_snf_rule"]["value"], rule)
        self.assertEqual(hospital["qualified_snf_rule"]["source"], "engine/rules.json")
        if rule is None:
            self.assertEqual(hospital["qualified_snf_rule"]["status"], "missing")
            self.assertEqual(hospital["qualified_snf_rule"]["note"], "Threshold pending clinician sign-off")
        self.assertEqual(hospital["max_distance_from_family_mi"]["status"], "placeholder")
