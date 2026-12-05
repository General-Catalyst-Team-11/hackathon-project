import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from engine import pipeline, score
from scoring.score import score as score_medication


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/synthetic"
FIXTURES = ROOT / "engine/fixtures"
EXPECTED = {
    "SYN-001": ((1, 1), (2, 1)),
    "SYN-002": ((2, 1), (2, 1)),
    "SYN-003": ((1, 1), (1, 1)),
    "SYN-004": ((1, 1), (2, 1)),
    "SYN-005": ((1, 1), (1, 1)),
}


class OfflinePatientTest(unittest.TestCase):
    def test_reviewed_fixtures_use_no_model_or_sidecar_and_preserve_clinician_placement(self):
        for pid, expected in EXPECTED.items():
            with self.subTest(pid=pid), tempfile.TemporaryDirectory() as directory:
                data = DATA if pid == "SYN-001" else DATA / "patients" / pid
                record_path = data / "patient_record.json"
                record = json.loads(record_path.read_text())
                key = json.loads((data / "expected_findings.json").read_text())
                fixture = FIXTURES / f"{pid}_raw_extraction.json"
                raw = json.loads(fixture.read_text())
                with patch("sys.argv", ["engine.pipeline", str(record_path), "--raw-extraction",
                                        str(fixture), "--out-dir", directory]), patch(
                    "engine.extract.llm.chat_json", side_effect=AssertionError("Unexpected extraction call")
                ), patch("med_engine.rules.judge", side_effect=AssertionError("Unexpected medication judge")), \
                        contextlib.redirect_stdout(io.StringIO()):
                    pipeline.main()
                output = json.loads((Path(directory) / "findings.json").read_text())
                document_stages = raw["document_stages"]
                document_ids = set(document_stages) if isinstance(document_stages, dict) else {
                    mapping["document"] for mapping in document_stages
                }
                self.assertEqual(document_ids, {d["id"] for d in record["documents"]})
                self.assertEqual(output["extraction_stats"], {"facts": len(raw["facts"]), "rejected_quotes": 0})
                self.assertEqual(score.check_evidence(output, record)[0], [])
                with contextlib.redirect_stdout(io.StringIO()):
                    meds = score_medication(key, output, "medication", record)
                self.assertEqual(meds["caught"], meds["total"])
                self.assertEqual((meds["extras"], meds["false_flags"], meds["bad_quotes"]), (0, 0, 0))
                if pid in ("SYN-003", "SYN-005"):
                    discharge_gap = next(f for f in output["findings"] if f["type"] == "communication_gap"
                                         and "hospital_discharge" in f["stages"])
                    self.assertIn("C-6", discharge_gap["rule_ids"])
                    self.assertTrue(any(e["source"] == "DOC-06" and "interpreter" in e["quote"]
                                        for e in discharge_gap["evidence"]))
                    expected_id = "F3" if pid == "SYN-003" else "F5"
                    matched, _, _ = score.score(output, key, ["monitoring", "facility"])
                    expected_finding, actual = next((e, f) for e, f in matched if e["id"] == expected_id)
                    self.assertIsNotNone(actual, f"Unmatched finding {expected_id}")
                    self.assertEqual(actual["severity"], expected_finding["severity"])
                    if pid == "SYN-005":
                        self.assertIn("C-4", actual["rule_ids"])
                        self.assertIn("Low blood sugar:", actual["explanation"])

                for stage, (calculated, allowed) in zip(("hospital_discharge", "snf_day4"), expected):
                    tier = output["tiers"][stage]
                    self.assertEqual((tier["calculated_tier"], tier["allowed_tier"]), (calculated, allowed))
                    if calculated == allowed:
                        self.assertEqual(tier["blocked_by"], [])
                    else:
                        self.assertIn("G-1", tier["blocked_by"])
                    if stage == "snf_day4" and pid in ("SYN-001", "SYN-004"):
                        finding = next(f for f in output["findings"] if f["type"] == "communication_gap"
                                       and stage in f["stages"])
                        self.assertEqual(finding["severity"], "medium")
                        self.assertIn(finding["id"], tier["blocked_by"])
                        self.assertTrue(any("supervision" in missing for missing in tier["missing"]))


class EngineScorerTest(unittest.TestCase):
    def test_evidence_checks_task_stages_beyond_latest_and_respects_vector_filter(self):
        record = {"patient": {}, "documents": [{"id": "D1", "text": "Resume when eating."}]}
        good = {"source": "D1", "quote": "Resume when eating."}
        bad = {"source": "D1", "quote": "Resume now."}
        output = {"findings": [], "tasks": [{"id": "T1", "evidence": [good], "stage_details": {
            "hospital_discharge": {"evidence": [bad]},
            "snf_day4": {"evidence": [good]},
        }}]}
        self.assertEqual(score.check_evidence(output, record, ["medication"]),
                         ([("T1 (hospital_discharge)", "D1")], 0))
        self.assertEqual(score.check_evidence(output, record, ["monitoring"]), ([], 0))

    def test_evidence_checks_exact_substrings_and_rejects_unknown_sources(self):
        record = {"patient": {"allergies": ["Example allergy"]},
                  "documents": [{"id": "D1", "text": "Reviewed today."}]}
        output = {"findings": [{"id": "M1", "vector": "medication", "evidence": [
            {"source": "D1", "quote": "Reviewed today"},
            {"source": "D1", "quote": "reviewed today"},
            {"source": "D1", "quote": ""},
            {"source": "D2", "quote": "Reviewed today"},
            {"source": "patient.allergies", "quote": "Example allergy"},
        ]}]}
        self.assertEqual(score.check_evidence(output, record), ([("M1", "D1"), ("M1", "D1"), ("M1", "D2")], 0))

    def test_expectations_check_severity_and_resolve_key_blocker_ids(self):
        expected = {"id": "F5", "severity": "medium"}
        actual = {"id": "COM-2", "severity": "low"}
        key = {"tiers": {"snf_day4": {"calculated_tier": 2, "allowed_tier": 1, "blocked_by": ["F5", "G-1"]}}}
        out = {"tiers": {"snf_day4": {"calculated_tier": 2, "allowed_tier": 2, "blocked_by": ["G-1", "COM-2"]}}}
        self.assertEqual(score.check_expectations(out, key, [(expected, actual)]),
                         ([("F5", "medium", "low")], [("snf_day4", "allowed_tier", 1, 2)]))
        out["tiers"]["snf_day4"]["blocked_by"] = []
        self.assertIn(("snf_day4", "blocked_by", ["COM-2", "G-1"], []),
                      score.check_expectations(out, key, [(expected, actual)])[1])
