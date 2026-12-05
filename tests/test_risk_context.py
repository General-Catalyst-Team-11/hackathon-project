"""Risk context tests. All records are SYNTHETIC."""
import copy
import json
import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.environ.setdefault("JUDGE", "stub")

from med_engine.run import run  # noqa: E402

SYN001 = os.path.join(ROOT, "data", "synthetic", "patient_record.json")


def oxy(res):
    return next(f for f in res["findings"] if f["type"] == "duration" and f["concerns"] == ["oxycodone"])


def run_variant(edit):
    rec = json.load(open(SYN001))
    rec = copy.deepcopy(rec)
    edit(rec)
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
        json.dump(rec, fh)
    try:
        return run(fh.name)
    finally:
        os.unlink(fh.name)


class TestRiskContext(unittest.TestCase):
    def test_demo_patient_fall_raises_oxycodone(self):
        f = oxy(run(SYN001))
        # Opioid discrepancies are high before context (clinician rules table SEV-HIGH, Dec 4, 2026).
        self.assertEqual(f["severity_before_context"], "high")
        self.assertEqual(f["severity"], "high")
        self.assertEqual(f["risk_factors"][0]["evidence"]["source"], "DOC-02")

    def test_copd_cited_from_document(self):
        def edit(rec):
            doc = next(d for d in rec["documents"] if d["id"] == "DOC-02")
            doc["text"] += " Also has COPD on home inhalers."
        f = oxy(run_variant(edit))
        conditions = {r["condition"] for r in f["risk_factors"]}
        self.assertIn("copd", conditions)
        self.assertIn("slow breathing", f["explanation"])
        self.assertEqual(f["severity"], "high")  # raised one level, capped at high

    def test_no_diagnosis_no_raise(self):
        def edit(rec):
            for d in rec["documents"]:
                d["text"] = d["text"].replace("after a fall at home", "at home").replace("Fall precautions", "Precautions").replace("fracture", "injury")
            rec["episode"]["reason"] = "Left femoral neck"
        f = oxy(run_variant(edit))
        self.assertEqual(f["severity"], "high")  # opioid class sets high; no diagnosis adds no risk factor
        self.assertNotIn("risk_factors", f)

    def test_history_list_used_when_no_document(self):
        def edit(rec):
            for d in rec["documents"]:
                d["text"] = d["text"].replace("after a fall at home", "at home").replace("Fall precautions", "Precautions").replace("fracture", "injury")
            rec["patient"]["history"].append("Obstructive sleep apnea")
        f = oxy(run_variant(edit))
        self.assertEqual(f["risk_factors"][0]["evidence"]["source"], "patient.history")


if __name__ == "__main__":
    unittest.main()
