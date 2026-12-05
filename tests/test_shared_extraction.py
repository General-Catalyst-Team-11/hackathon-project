import json
import os
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from unittest.mock import Mock, patch

from engine import extract, llm, pipeline, rules_engine
from med_engine.intent import shared_intent


ROOT = Path(__file__).resolve().parents[1]
PATIENT = ROOT / "data/synthetic/patient_record.json"
FIXTURE = ROOT / "engine/fixtures/SYN-001_raw_extraction.json"


class SharedExtractionTest(unittest.TestCase):
    def setUp(self):
        self.record = json.loads(PATIENT.read_text())
        self.raw = json.loads(FIXTURE.read_text())

    def test_clean_facts_requires_exact_quotes_and_valid_shapes(self):
        fact = self.raw["facts"][0]
        quote = fact["quote"]
        stages, facts, rejected = extract.clean_facts(self.record, {"facts": [
            fact,
            {**fact, "quote": quote.upper()},
            {**fact, "quote": quote.replace("daily", "dailx")},
            {**fact, "quote": f'"{quote}"'},
            {**fact, "quote": " "},
            {**fact, "quote": 1},
            {**fact, "document": ["DOC-01"]},
            {**fact, "document": "DOC-02"},
            {**fact, "document": "DOC-UNKNOWN"},
            {**fact, "kind": "unknown"},
            {**fact, "kind": "monitoring", "factor": "wound", "level": "assisted"},
            {**fact, "action": None},
            {**fact, "dose": 20},
            {**fact, "kind": "communication", "with": [False]},
            [],
        ]})
        self.assertEqual([(f["quote"], f["quote_check"]) for f in facts], [(quote, "exact")])
        self.assertEqual(len(rejected), 14)
        self.assertEqual(stages[fact["document"]], "home")

    def test_cache_reverifies_saved_facts_and_invalidates_on_profile_change(self):
        fact = self.raw["facts"][0]
        cache = {
            "documents_hash": extract.doc_hash(self.record),
            "facts": [fact, {**fact, "quote": fact["quote"].upper()}],
        }
        with tempfile.TemporaryDirectory() as directory, patch.object(extract, "extract") as live:
            path = Path(directory) / "extraction.json"
            path.write_text(json.dumps(cache))
            result = pipeline.load_extraction(self.record, path, refresh=False)
            self.assertEqual(len(result["facts"]), 1)
            self.assertEqual(len(result["rejected"]), 1)
            live.assert_not_called()
            self.record["patient"]["age"] += 1
            live.return_value = {"documents_hash": extract.doc_hash(self.record), "facts": []}
            self.assertNotEqual(live.return_value["documents_hash"], cache["documents_hash"])
            self.assertEqual(pipeline.load_extraction(self.record, path, refresh=False), live.return_value)
            live.assert_called_once_with(self.record)

    def test_strict_request_failure_does_not_make_a_second_call(self):
        service = Mock()
        service.chat.completions.create.side_effect = RuntimeError("request failed")
        with patch.object(llm, "client", return_value=service):
            with self.assertRaisesRegex(RuntimeError, "request failed"):
                llm.chat_json("system", "user", schema={"type": "object"})
        request = service.chat.completions.create
        request.assert_called_once()
        self.assertEqual(request.call_args.kwargs["response_format"]["type"], "json_schema")

    def test_pipeline_cli_writes_unified_findings_without_a_medication_judge(self):
        with tempfile.TemporaryDirectory() as directory, patch.dict(os.environ, {"JUDGE": "openai"}):
            with patch("sys.argv", ["engine.pipeline", str(PATIENT), "--raw-extraction", str(FIXTURE),
                                    "--out-dir", directory]), patch("med_engine.rules.judge") as judge:
                pipeline.main()
                judge.assert_not_called()
            output = json.loads((Path(directory) / "findings.json").read_text())
        self.assertEqual(Counter(f["vector"] for f in output["findings"]),
                         {"medication": 5, "monitoring": 7, "facility": 1})
        self.assertEqual([t["status"] for t in output["tasks"]], ["overdue"])
        self.assertEqual(output["extraction_stats"], {"facts": 49, "rejected_quotes": 0})
        self.assertTrue(any(f["type"] == "duplication" for f in output["findings"]))

    def test_shared_stop_suppresses_only_a_verified_same_transition_omission(self):
        doc = next(d for d in self.record["documents"] if d["id"] == "DOC-06")
        quote = "Atorvastatin was permanently discontinued."
        unrelated = "Furosemide was stopped."
        no_stop = "Atorvastatin was reviewed."
        incoming = "Furosemide stopped and was replaced by atorvastatin."
        doc["text"] += "\n" + "\n".join((quote, unrelated, no_stop))
        doc["text"] += "\n" + incoming
        fact = {"kind": "medication", "document": doc["id"], "quote": quote,
                "drug": "atorvastatin", "action": "stop"}
        for facts, omitted in (([], True), ([{**fact, "quote": quote.upper()}], True),
                               ([{**fact, "quote": unrelated}], True),
                               ([{**fact, "quote": no_stop}], True),
                               ([{**fact, "action": "hold"}], True), ([fact], False),
                               ([{**fact, "quote": incoming}], True)):
            with self.subTest(facts=facts):
                _, verified, rejected = extract.clean_facts(
                    self.record, {**self.raw, "facts": self.raw["facts"] + facts})
                output = pipeline.run(self.record, {"facts": verified, "rejected": rejected})
                self.assertEqual(any(f["type"] == "omission" and f["concerns"] == ["atorvastatin"]
                                     for f in output["findings"]), omitted)

    def test_shared_switch_suppresses_outgoing_omission(self):
        doc = next(d for d in self.record["documents"] if d["id"] == "DOC-06")
        quote = "Atorvastatin was replaced by rosuvastatin."
        doc["text"] += "\n" + quote
        fact = {"kind": "medication", "document": doc["id"], "quote": quote,
                "drug": "atorvastatin", "action": "stop"}
        _, facts, rejected = extract.clean_facts(
            self.record, {**self.raw, "facts": self.raw["facts"] + [fact]})
        output = pipeline.run(self.record, {"facts": facts, "rejected": rejected})
        self.assertFalse(any(f["type"] == "omission" and f["concerns"] == ["atorvastatin"]
                             for f in output["findings"]))

    def test_shared_switch_is_stop_evidence_despite_unrelated_negative_symptom(self):
        doc = next(d for d in self.record["documents"] if d["id"] == "DOC-06")
        quote = "Patient had no further hypoglycemia and was switched from insulin to insulin glargine"
        doc["text"] += "\n" + quote
        stop = {"kind": "medication", "document": doc["id"], "quote": quote,
                "drug": "insulin", "action": "stop"}
        _, facts, rejected = extract.clean_facts(self.record, {**self.raw, "facts": [stop]})
        self.assertEqual(rejected, [])
        output = pipeline.run(self.record, {"facts": facts, "rejected": rejected})
        self.assertFalse(any(f["type"] == "omission" and f["concerns"] == ["insulin lispro"]
                             for f in output["findings"]))

    def test_shared_additive_switch_is_affirmative_with_or_without_explicit_stop(self):
        doc = next(d for d in self.record["documents"] if d["id"] == "DOC-06")
        prior = next(f for f in self.raw["facts"] if f.get("drug") == "insulin lispro")
        additive_clauses = [
            (f"Patient was not {adverb}", "also received counseling")
            for adverb in ("merely", "simply", "only", "just", "solely", "purely", "exclusively")
        ]
        additive_clauses.extend((
            ("Patient has not only been", "also received counseling"),
            ("Patient was not only", "was also counseled"),
            ("Patient was not only", "additionally received counseling"),
            ("Patient was not only", "received counseling too"),
            ("Patient was not only", "was given counseling too before discharge"),
            ("Patient was not only", "received counseling too at the clinic"),
            ("Patient was not only", "received counseling as well"),
        ))
        for prefix, additive_clause in additive_clauses:
            for linked_stop in ("", " after insulin was stopped"):
                with self.subTest(prefix=prefix, additive_clause=additive_clause, linked_stop=bool(linked_stop)):
                    quote = (f"{prefix} switched from insulin to insulin glargine"
                             f"{linked_stop}, but {additive_clause}.")
                    doc["text"] += "\n" + quote
                    base = {"kind": "medication", "document": doc["id"], "quote": quote}
                    order = {**base, "drug": "insulin glargine", "action": "new"}
                    stop = {**base, "drug": "insulin", "action": "stop"}
                    _, facts, rejected = extract.clean_facts(self.record, {**self.raw, "facts": [prior, order, stop]})
                    self.assertEqual(rejected, [])
                    output = pipeline.run(self.record, {"facts": facts, "rejected": rejected})
                    self.assertFalse(any(f["type"] == "omission" and f["concerns"] == ["insulin lispro"]
                                         for f in output["findings"]))
                    self.assertEqual(output["tiers"]["hospital_discharge"]["tier"], 2)

    def test_shared_imperative_stop_distinguishes_dosage_from_formulation(self):
        doc = next(d for d in self.record["documents"] if d["id"] == "DOC-06")
        raw_facts = [f for f in self.raw["facts"] if not (f.get("drug") == "insulin" and f.get("action") == "stop")]
        for quote, drug, candidate, omitted in (
            ("Discontinue atorvastatin 40 mg daily.", "atorvastatin", "atorvastatin", False),
            ("Stop insulin lispro 4 units twice daily.", "insulin lispro", "insulin lispro", False),
            ("Discontinue insulin glargine.", "insulin", "insulin lispro", True),
            ("Discontinue insulin glargine 10 units nightly.", "insulin", "insulin lispro", True),
            ("Discontinue insulin 70/30.", "insulin", "insulin lispro", True),
        ):
            with self.subTest(quote=quote):
                doc["text"] += "\n" + quote
                fact = {"kind": "medication", "document": doc["id"], "quote": quote,
                        "drug": drug, "action": "stop"}
                _, facts, rejected = extract.clean_facts(self.record, {**self.raw, "facts": raw_facts + [fact]})
                self.assertEqual(rejected, [])
                output = pipeline.run(self.record, {"facts": facts, "rejected": rejected})
                self.assertEqual(any(f["type"] == "omission" and f["concerns"] == [candidate]
                                     for f in output["findings"]), omitted)

    def test_monitoring_drops_discontinued_insulin_at_and_after_discharge(self):
        _, facts, rejected = extract.clean_facts(self.record, self.raw)
        self.assertEqual(rejected, [])
        ctx = rules_engine.Context(self.record, {"facts": facts})
        for stage in ("inpatient", "hospital_discharge", "snf_admission", "snf_day4"):
            with self.subTest(stage=stage):
                names = [drug for drug, _, _ in ctx.high_risk_meds(stage)]
                self.assertEqual("insulin lispro" in names, stage == "inpatient")

    def test_shared_imperative_stop_distinguishes_concentration_from_reason(self):
        doc = next(d for d in self.record["documents"] if d["id"] == "DOC-06")
        prior = next(f for f in self.raw["facts"] if f.get("drug") == "insulin lispro")
        stage = "hospital_discharge"
        doc["text"] += "\nVitals stable."
        vitals = {"kind": "monitoring", "document": doc["id"], "quote": "Vitals stable.",
                  "factor": "vitals", "level": "stable"}
        for suffix, stopped in (
            ("500 units per mL", False),
            ("500 units per 1 milliliter", False),
            ("500 units / mL", False),
            ("500 units/mL", False),
            ("4 units per physician order", True),
            ("per discharge instructions", True),
        ):
            with self.subTest(suffix=suffix):
                quote = f"Discontinue insulin {suffix}."
                doc["text"] += "\n" + quote
                stop = {"kind": "medication", "document": doc["id"], "quote": quote,
                        "drug": "insulin", "action": "stop"}
                _, facts, rejected = extract.clean_facts(self.record, {**self.raw, "facts": [prior, vitals, stop]})
                self.assertEqual(rejected, [])
                output = pipeline.run(self.record, {"facts": facts, "rejected": rejected})
                self.assertEqual(any(f["type"] == "omission" and f["concerns"] == ["insulin lispro"]
                                     for f in output["findings"]), not stopped)
                self.assertEqual(output["tiers"][stage]["tier"], 3 if stopped else 2)

    def test_monitoring_keeps_a_named_replacement_independent_of_fact_order(self):
        doc = next(d for d in self.record["documents"] if d["id"] == "DOC-06")
        prior = next(f for f in self.raw["facts"] if f.get("drug") == "insulin lispro")
        stage = "hospital_discharge"
        switch = "Switched from insulin to insulin glargine."
        stop_only = "Insulin stopped."
        replacement_with_dose = "Insulin stopped and was replaced by insulin glargine 10 units nightly."
        timed_stop = "At discharge, insulin stopped"
        timed_switch = f"{timed_stop} and was replaced by insulin glargine 10 units nightly."
        linked_switches = (
            "Switched from insulin to insulin glargine 10 units nightly after insulin was stopped for hypoglycemia.",
            "Switched from insulin to insulin glargine 10 units nightly following discontinuing insulin.",
            "After insulin was stopped for hypoglycemia, switched from insulin to insulin glargine.",
            "No dizziness reported; switched from insulin to insulin glargine after insulin was stopped.",
            "Patient had no further hypoglycemia and insulin stopped and was replaced by insulin glargine",
            "Switched from insulin to insulin glargine, not to stop insulin but to simplify dosing.",
            "Patient was not only switched from insulin to insulin glargine but also received counseling",
            "Patient was not only switched from insulin to insulin glargine after insulin was stopped "
            "but also received counseling.",
        )
        stable_vitals = "Vitals stable."
        original_text = doc["text"] + "\n" + stable_vitals
        base = {"kind": "medication", "document": doc["id"]}
        vitals = {"kind": "monitoring", "document": doc["id"], "quote": stable_vitals,
                  "factor": "vitals", "level": "stable"}
        for stop_quote, new_quote in ((switch, switch), ("Insulin stopped", replacement_with_dose),
                                     (timed_stop, timed_switch),
                                     *((quote, quote) for quote in linked_switches),
                                     (replacement_with_dose, replacement_with_dose), (stop_only, None)):
            doc["text"] = original_text + "\n" + (new_quote or stop_quote)
            stop = {**base, "quote": stop_quote, "drug": "insulin", "action": "stop"}
            orders = [stop]
            if new_quote:
                orders.append({**base, "quote": new_quote, "drug": "insulin glargine", "action": "new"})
            for ordered in (orders, list(reversed(orders))) if new_quote else (orders,):
                with self.subTest(stop=stop_quote, new=new_quote, order=[f["action"] for f in ordered]):
                    _, facts, rejected = extract.clean_facts(self.record, {**self.raw, "facts": [prior, vitals, *ordered]})
                    self.assertEqual(rejected, [])
                    extraction = {"facts": facts, "rejected": rejected}
                    ctx = rules_engine.Context(self.record, extraction)
                    self.assertEqual([drug for drug, _, _ in ctx.high_risk_meds(stage)],
                                     ["insulin glargine"] if new_quote else [])
                    self.assertEqual(pipeline.run(self.record, extraction)["tiers"][stage]["tier"],
                                     2 if new_quote else 3)

    def test_monitoring_does_not_protect_a_negated_switch_from_a_verified_stop(self):
        doc = next(d for d in self.record["documents"] if d["id"] == "DOC-06")
        prior = next(f for f in self.raw["facts"] if f.get("drug") == "insulin lispro")
        prior_doc = next(d for d in self.record["documents"] if d["id"] == prior["document"])
        prior = {**prior, "quote": "Continue insulin glargine.", "drug": "insulin glargine", "action": "continue"}
        prior_doc["text"] += "\n" + prior["quote"]
        doc["text"] += "\nVitals stable."
        vitals = {"kind": "monitoring", "document": doc["id"], "quote": "Vitals stable.",
                  "factor": "vitals", "level": "stable"}
        prefixes = ("Patient was never", "Patient was not", "Patient wasn't", "Patient didn’t get",
                    "Patient was no longer", "Patient had not ever been", "Patient was not to be",
                    "Patient was not ultimately", "Patient was not successfully", "Patient had not yet actually",
                    "Patient was not exclusively")
        stop_switch = "switched from insulin to insulin glargine after insulin was stopped"
        switch = f"{stop_switch} for hypoglycemia"
        for quote in (*(f"{prefix} {switch}." for prefix in prefixes),
                      f"Patient was never exclusively {switch}; the team decided to use metformin instead.",
                      *(f"Patient was {negator} exclusively {stop_switch}, "
                        "but glargine was too expensive so metformin was used instead." for negator in ("never", "not")),
                      f"Patient was not only {switch}, but started metformin instead. The patient also got counseling."):
            with self.subTest(quote=quote):
                doc["text"] += "\n" + quote
                stop = {"kind": "medication", "document": doc["id"], "quote": quote,
                        "drug": "insulin", "action": "stop"}
                _, facts, rejected = extract.clean_facts(self.record, {**self.raw, "facts": [prior, vitals, stop]})
                self.assertEqual(rejected, [])
                extraction = {"facts": facts, "rejected": rejected}
                self.assertEqual(pipeline.run(self.record, extraction)["tiers"]["hospital_discharge"]["tier"], 3)

    def test_monitoring_stops_replacement_after_a_separate_later_stop_in_the_same_note(self):
        doc = next(d for d in self.record["documents"] if d["id"] == "DOC-06")
        prior = next(f for f in self.raw["facts"] if f.get("drug") == "insulin lispro")
        stage = "hospital_discharge"
        switch = "Switched from insulin to insulin glargine on hospital day 2."
        later_stop = "Insulin discontinued at discharge."
        both = f"{switch} {later_stop}"
        repeated_stop = "Insulin stopped"
        repeated_switch = f"{repeated_stop} and was replaced by insulin glargine."
        overlapping_stop = "from insulin to insulin glargine on day 2, then insulin stopped at discharge"
        overlapping_switch = f"Switched {overlapping_stop}."
        negated_then_stopped = ("Switched from insulin to insulin glargine, not to stop insulin but to simplify dosing. "
                                "Insulin stopped at discharge.")
        doc["text"] += f"\n{both}\n{repeated_switch} {repeated_stop} at discharge.\n{overlapping_switch}"
        doc["text"] += f"\n{negated_then_stopped}\nVitals stable."
        vitals = {"kind": "monitoring", "document": doc["id"], "quote": "Vitals stable.",
                  "factor": "vitals", "level": "stable"}
        base = {"kind": "medication", "document": doc["id"]}
        for order_quote, stop_quote in ((switch, later_stop), (both, later_stop), (repeated_switch, repeated_stop),
                                        (overlapping_switch, overlapping_stop), (overlapping_switch, overlapping_switch),
                                        (negated_then_stopped, negated_then_stopped)):
            with self.subTest(order_quote=order_quote, stop_quote=stop_quote):
                order = {**base, "quote": order_quote, "drug": "insulin glargine", "action": "new"}
                stop = {**base, "quote": stop_quote, "drug": "insulin", "action": "stop"}
                _, facts, rejected = extract.clean_facts(self.record, {**self.raw, "facts": [prior, vitals, order, stop]})
                self.assertEqual(rejected, [])
                extraction = {"facts": facts, "rejected": rejected}
                ctx = rules_engine.Context(self.record, extraction)
                self.assertEqual(ctx.high_risk_meds(stage), [])
                self.assertEqual(pipeline.run(self.record, extraction)["tiers"][stage]["tier"], 3)

    def test_monitoring_does_not_propagate_another_formulations_stop(self):
        doc = next(d for d in self.record["documents"] if d["id"] == "DOC-06")
        quote = "Insulin glargine stopped."
        doc["text"] += "\n" + quote
        stop = next(f for f in self.raw["facts"] if f.get("drug") == "insulin" and f.get("action") == "stop")
        stop["quote"] = quote
        _, facts, rejected = extract.clean_facts(self.record, self.raw)
        self.assertEqual(rejected, [])
        ctx = rules_engine.Context(self.record, {"facts": facts})
        self.assertIn("insulin lispro", [d for d, _, _ in ctx.high_risk_meds("hospital_discharge")])

    def test_shared_stop_accepts_base_name_but_not_a_different_formulation(self):
        stage = "hospital_discharge"
        fact = {"kind": "medication", "action": "stop", "stage": stage, "document": "DOC"}
        for drug, quote, expected in (
            ("insulin", "INSULIN stopped", "intended"),
            ("INSULIN LISPRO", "d/c insulin lispro", "intended"),
            ("insulin lispro", "Stop insulin at discharge.", "intended"),
            ("insulin lispro", "Insulin was discontinued.", "intended"),
            ("insulin", "The plan was not to stop insulin.", "unknown"),
            ("insulin", "Never stop insulin.", "unknown"),
            ("insulin", "No stopping insulin.", "unknown"),
            ("insulin", "Don't stop insulin.", "unknown"),
            ("insulin lispro", "Insulin glargine stopped.", "unknown"),
            ("insulin lispro", "Stop insulin glargine.", "unknown"),
            ("insulin", "Insulin glargine stopped.", "unknown"),
            ("insulin", "Insulin was replaced by metformin.", "intended"),
            ("insulin glargine", "insulin glargine stopped", "unknown"),
            ("insulin glargine", "Insulin stopped.", "unknown"),
            ("insulin", "Proinsulin stopped", "unknown"),
        ):
            with self.subTest(drug=drug, quote=quote):
                rec = {"_docs": {"DOC": {"text": quote}},
                       "_shared_facts": [{**fact, "drug": drug, "quote": quote}]}
                self.assertEqual(shared_intent(rec, "insulin lispro", stage)["answer"], expected)

    def test_shared_stop_with_live_formulation_label_does_not_flag_insulin_omission(self):
        stop = next(f for f in self.raw["facts"] if f.get("drug") == "insulin" and f.get("action") == "stop")
        stop["drug"] = "insulin lispro"
        _, facts, rejected = extract.clean_facts(self.record, self.raw)
        self.assertEqual(rejected, [])
        output = pipeline.run(self.record, {"facts": facts, "rejected": rejected})
        self.assertFalse(any(f["type"] == "omission" and "insulin lispro" in f["concerns"]
                             for f in output["findings"]))

    def test_shared_switch_quote_only_resolves_the_outgoing_drug(self):
        stage = "hospital_discharge"
        for quote in (
            "Atorvastatin was replaced by rosuvastatin.",
            "Atorvastatin stopped and was replaced by rosuvastatin.",
            "Stopped atorvastatin and replaced it with rosuvastatin.",
            "Switched from atorvastatin to rosuvastatin.",
            "Changed atorvastatin to rosuvastatin.",
            "Replaced atorvastatin with rosuvastatin.",
        ):
            for drug, expected in (("atorvastatin", "intended"), ("rosuvastatin", "unknown")):
                with self.subTest(quote=quote, drug=drug):
                    rec = {"_docs": {"DOC": {"text": quote}},
                           "_shared_facts": [{"kind": "medication", "action": "stop", "stage": stage,
                                              "document": "DOC", "drug": drug, "quote": quote}]}
                    self.assertEqual(shared_intent(rec, drug, stage)["answer"], expected)

    def test_legacy_medication_artifact_replaces_default_findings_and_tasks(self):
        _, facts, rejected = extract.clean_facts(self.record, self.raw)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "medication.json"
            path.write_text(json.dumps({"findings": [], "tasks": [{"id": "legacy-task"}]}))
            with patch("engine.pipeline.run_record") as medication:
                output = pipeline.run(self.record, {"facts": facts, "rejected": rejected}, path)
                medication.assert_not_called()
        self.assertEqual({f["vector"] for f in output["findings"]}, {"monitoring", "facility"})
        self.assertEqual(output["tasks"], [{"id": "legacy-task"}])
