"""Fixture tests for med_engine. All records are SYNTHETIC. Run: python3 -m unittest discover -s tests -v"""
import json
import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.environ.setdefault("JUDGE", "stub")

from med_engine.evidence import sentences  # noqa: E402
from med_engine.normalize import ingredient  # noqa: E402
from med_engine.run import run  # noqa: E402

FIX = os.path.join(ROOT, "tests", "fixtures")
SYN001 = os.path.join(ROOT, "data", "synthetic", "patient_record.json")


def ings(names):
    return frozenset(ingredient(n) for n in names)


def key(f):
    return (f["type"], ings(f["concerns"]))


class Base:
    path = None

    @classmethod
    def setUpClass(cls):
        with open(cls.path) as fh:
            cls.rec = json.load(fh)
        cls.docs = {d["id"]: d["text"] for d in cls.rec["documents"]}
        cls.res = run(cls.path)
        cls.keys = {key(f): f for f in cls.res["findings"]}

    def find(self, type_, drugs):
        return self.keys.get((type_, ings(drugs)))

    def assertFinding(self, type_, drugs, severity=None):
        f = self.find(type_, drugs)
        self.assertIsNotNone(f, f"missing {type_} {drugs}; got {sorted((k[0], sorted(k[1])) for k in self.keys)}")
        if severity:
            self.assertEqual(f["severity"], severity)
        return f

    def assertNotFlagged(self, drug):
        hits = [f for f in self.res["findings"] if ings(f["concerns"]) == ings([drug])]
        self.assertEqual(hits, [], f"{drug} should not be flagged")

    def test_evidence_quotes_exact(self):
        for f in self.res["findings"] + self.res["tasks"]:
            for e in f["evidence"]:
                if e["source"].startswith("DOC-"):
                    self.assertIn(e["quote"], self.docs[e["source"]], f"{f['type']} quote not exact")

    def test_every_finding_has_evidence(self):
        for f in self.res["findings"]:
            self.assertTrue(f["evidence"], f"{f['type']} {f['concerns']} has no evidence")


class FixtureSchema(unittest.TestCase):
    """The fixtures themselves: synthetic, 4 to 6 docs, every item's source names the drug."""

    def test_fixtures(self):
        files = sorted(f for f in os.listdir(FIX) if f.endswith("_synthetic.json"))
        self.assertEqual(len(files), 4)
        for name in files:
            with open(os.path.join(FIX, name)) as fh:
                rec = json.load(fh)
            self.assertIn("SYNTHETIC", rec["_synthetic"])
            self.assertTrue(4 <= len(rec["documents"]) <= 6, name)
            docs = {d["id"]: d["text"] for d in rec["documents"]}
            for stage, items in rec["medication_lists"].items():
                for i in items:
                    word = i["drug"].lower()
                    ok = any(word in s.lower() for s in sentences(docs[i["source"]]))
                    self.assertTrue(ok, f"{name} {stage} {i['drug']}: {i['source']} has no sentence naming it")


class TestSYN001(Base, unittest.TestCase):
    path = SYN001

    def test_omission_atorvastatin(self):
        self.assertFinding("omission", ["atorvastatin"])

    def test_duplication_metoprolol(self):
        self.assertFinding("duplication", ["metoprolol tartrate", "metoprolol succinate"], "high")

    def test_duration_enoxaparin(self):
        self.assertFinding("duration", ["enoxaparin"])

    def test_interaction_ibuprofen_enoxaparin(self):
        self.assertFinding("interaction", ["ibuprofen", "enoxaparin"], "high")

    def test_task_lisinopril_overdue(self):
        t = [t for t in self.res["tasks"] if ings(t["concerns"]) == ings(["lisinopril"])]
        self.assertEqual(len(t), 1)
        self.assertEqual(t[0]["status"], "overdue")
        self.assertEqual(t[0]["stage_statuses"], {
            "hospital_discharge": "open",
            "snf_admission": "open",
            "snf_day4": "overdue",
        })

    def test_must_not_flag(self):
        for d in ("metformin", "insulin lispro", "lisinopril"):
            self.assertNotFlagged(d)


class TestSYN002(Base, unittest.TestCase):
    path = os.path.join(FIX, "syn002_synthetic.json")

    def test_omission_furosemide(self):
        self.assertFinding("omission", ["furosemide"], "high")

    def test_must_not_flag_hydrochlorothiazide(self):
        self.assertNotFlagged("hydrochlorothiazide")


class TestSYN003(Base, unittest.TestCase):
    path = os.path.join(FIX, "syn003_synthetic.json")

    def test_duration_prednisone(self):
        f = self.assertFinding("duration", ["prednisone"])
        self.assertEqual(f["stages"], ["hospital_discharge", "snf_admission"])

    def test_omission_apixaban_high(self):
        self.assertFinding("omission", ["apixaban"], "high")

    def test_must_not_flag_azithromycin(self):
        self.assertNotFlagged("azithromycin")


class TestSYN004(Base, unittest.TestCase):
    path = os.path.join(FIX, "syn004_synthetic.json")

    def test_allergy_enoxaparin(self):
        f = self.assertFinding("allergy_conflict", ["enoxaparin"], "high")
        self.assertEqual(f["stages"], ["snf_admission"])

    def test_interaction_two_anticoagulants(self):
        self.assertFinding("interaction", ["dabigatran", "enoxaparin"], "high")

    def test_must_not_flag_dabigatran(self):
        self.assertNotFlagged("dabigatran")


class TestSYN005(Base, unittest.TestCase):
    path = os.path.join(FIX, "syn005_synthetic.json")

    def test_dose_insulin_discharge_to_snf(self):
        f = self.assertFinding("dose", ["insulin glargine"], "high")
        self.assertEqual(f["stages"], ["hospital_discharge", "snf_admission"])

    def test_must_not_flag_metformin(self):
        self.assertNotFlagged("metformin")

    def test_metformin_hold_retains_discharge_condition_and_stage_evidence(self):
        packet = os.path.join(ROOT, "data", "synthetic", "patients", "SYN-005", "patient_record.json")
        task = next(t for t in run(packet)["tasks"] if t["concerns"] == ["metformin"])
        for stage, sources in (
            ("hospital_discharge", ["DOC-06"]),
            ("snf_admission", ["DOC-06", "DOC-07"]),
            ("snf_day4", ["DOC-06", "DOC-07", "DOC-10"]),
        ):
            with self.subTest(stage=stage):
                details = task["stage_details"][stage]
                self.assertEqual(task["stage_statuses"][stage], "open")
                self.assertIn("at least 75 percent of meals", details["description"])
                self.assertEqual([e["source"] for e in details["evidence"]], sources)
                self.assertIn("at least 75 percent of meals", details["evidence"][0]["quote"])


if __name__ == "__main__":
    unittest.main()
