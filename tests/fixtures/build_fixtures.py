"""Regenerate the SYNTHETIC test fixtures: python3 tests/fixtures/build_fixtures.py"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SYN = "SYNTHETIC DATA. Fictional test fixture for med_engine tests. Not a real person, not clinical guidance."


def it(drug, dose, route, freq, status, src, stop=None, reason=None):
    d = {"drug": drug, "dose": dose, "route": route, "frequency": freq, "status": status}
    if reason is not None or status in ("held", "stopped"):
        d["reason"] = reason
    else:
        d["stop_date"] = stop
    d["source"] = src
    return d


def rec(pid, name, age, sex, allergies, docs, meds, expect):
    return {"_synthetic": SYN, "schema_version": "0.1",
            "patient": {"id": pid, "display_name": name, "age": age, "sex": sex, "allergies": allergies},
            "documents": [{"id": i, "type": t, "date": d, "text": x} for i, t, d, x in docs],
            "medication_lists": meds, "_test_expectations": expect}


F = {}

F["syn002"] = rec("SYN-002", "Walter Brandt (synthetic)", 68, "M", ["No known drug allergies"], [
    ("DOC-01", "Home medication list", "2026-11-01", "Active fills: hydrochlorothiazide 25 mg tablet, 1 daily. Lisinopril 20 mg tablet, 1 daily."),
    ("DOC-02", "Admission note", "2026-11-02", "68M with decompensated heart failure, weight up 4 kg. Hydrochlorothiazide held on admission. Furosemide 40 mg IV twice daily started for diuresis. Lisinopril continued."),
    ("DOC-03", "Hospital discharge summary", "2026-11-07", "Discharge to SNF for strengthening. Hydrochlorothiazide stopped, replaced by furosemide. Furosemide 40 mg by mouth daily. Lisinopril 20 mg daily. Daily weights, fluid restriction 1.5 L."),
    ("DOC-04", "SNF admission orders", "2026-11-07", "Admission medication orders, transcribed from home medication list: lisinopril 20 mg daily. Daily weights. PT 5 days per week."),
    ("DOC-05", "SNF day 4 nursing note", "2026-11-10", "Weight up 2.5 kg since admission. Lisinopril given. No call to the nephew documented."),
], {
    "home": [it("hydrochlorothiazide", "25 mg", "oral", "daily", "active", "DOC-01"),
             it("lisinopril", "20 mg", "oral", "daily", "active", "DOC-01")],
    "inpatient": [it("hydrochlorothiazide", "25 mg", "oral", "daily", "held", "DOC-02", reason="Heart failure, IV diuresis"),
                  it("furosemide", "40 mg", "intravenous", "twice daily", "active", "DOC-02"),
                  it("lisinopril", "20 mg", "oral", "daily", "active", "DOC-02")],
    "hospital_discharge": [it("hydrochlorothiazide", "25 mg", "oral", "daily", "stopped", "DOC-03", reason="Replaced by furosemide"),
                           it("furosemide", "40 mg", "oral", "daily", "active", "DOC-03"),
                           it("lisinopril", "20 mg", "oral", "daily", "active", "DOC-03")],
    "snf_admission": [it("lisinopril", "20 mg", "oral", "daily", "active", "DOC-04")],
    "snf_day4": [it("lisinopril", "20 mg", "oral", "daily", "active", "DOC-05")],
}, {"findings": [["omission", ["furosemide"]]], "must_not_flag": ["hydrochlorothiazide"]})

F["syn003"] = rec("SYN-003", "Frank Kowalski (synthetic)", 72, "M", ["No known drug allergies"], [
    ("DOC-01", "Home medication list", "2026-11-01", "Active fills: apixaban 5 mg tablet, 1 twice daily. Tiotropium 18 mcg inhaled daily."),
    ("DOC-02", "Admission note", "2026-11-02", "72M with COPD exacerbation and pneumonia, atrial fibrillation on apixaban. Azithromycin 500 mg daily for 5 days started. Prednisone 40 mg daily for 5 days, stop 2026-11-06. Tiotropium continued."),
    ("DOC-03", "Procedure note", "2026-11-04", "Bronchoscopy planned. Apixaban held for the procedure."),
    ("DOC-04", "Hospital discharge summary", "2026-11-06", "Discharge to SNF on home oxygen 2 L. Azithromycin stopped after completing the 5-day course. Prednisone 40 mg daily, last dose 2026-11-06. Tiotropium 18 mcg daily."),
    ("DOC-05", "SNF admission orders", "2026-11-06", "Admission medication orders: prednisone 40 mg daily. Tiotropium 18 mcg inhaled daily. Oxygen 2 L continuous."),
], {
    "home": [it("apixaban", "5 mg", "oral", "twice daily", "active", "DOC-01"),
             it("tiotropium", "18 mcg", "inhaled", "daily", "active", "DOC-01")],
    "inpatient": [it("apixaban", "5 mg", "oral", "twice daily", "held", "DOC-03", reason="Held for bronchoscopy"),
                  it("azithromycin", "500 mg", "oral", "daily", "active", "DOC-02", stop="2026-11-06"),
                  it("prednisone", "40 mg", "oral", "daily", "active", "DOC-02", stop="2026-11-06"),
                  it("tiotropium", "18 mcg", "inhaled", "daily", "active", "DOC-02")],
    "hospital_discharge": [it("prednisone", "40 mg", "oral", "daily", "active", "DOC-04", stop="2026-11-06"),
                           it("tiotropium", "18 mcg", "inhaled", "daily", "active", "DOC-04")],
    "snf_admission": [it("prednisone", "40 mg", "oral", "daily", "active", "DOC-05"),
                      it("tiotropium", "18 mcg", "inhaled", "daily", "active", "DOC-05")],
}, {"findings": [["duration", ["prednisone"]], ["omission", ["apixaban"]]],
    "high": [["omission", ["apixaban"]]], "must_not_flag": ["azithromycin"]})

F["syn004"] = rec("SYN-004", "Irina Sokolova (synthetic)", 72, "F",
                  ["Heparin - heparin-induced thrombocytopenia", "Enoxaparin - heparin-induced thrombocytopenia",
                   "Dalteparin - heparin-induced thrombocytopenia"], [
    ("DOC-01", "Home medication list", "2026-11-01", "Active fills: dabigatran 150 mg capsule, 1 twice daily. Atorvastatin 80 mg tablet, 1 at bedtime."),
    ("DOC-02", "Admission note", "2026-11-02", "72F with new small left stroke and right-sided weakness. Dabigatran held for 2 days after the stroke, plan to resume on day 3. Atorvastatin continued."),
    ("DOC-03", "Hospital discharge summary", "2026-11-06", "Discharge to SNF for stroke rehab. Dabigatran resumed 2026-11-04 per neurology plan, 150 mg twice daily. Atorvastatin 80 mg at bedtime. No heparin products: history of heparin-induced thrombocytopenia."),
    ("DOC-04", "SNF admission orders", "2026-11-06", "Admission medication orders: dabigatran 150 mg twice daily. Atorvastatin 80 mg at bedtime. Enoxaparin 40 mg subcutaneous daily for clot prevention."),
    ("DOC-05", "SNF day 4 nursing note", "2026-11-09", "Enoxaparin given this morning. Dabigatran given. Preferred language not recorded on intake."),
], {
    "home": [it("dabigatran", "150 mg", "oral", "twice daily", "active", "DOC-01"),
             it("atorvastatin", "80 mg", "oral", "at bedtime", "active", "DOC-01")],
    "inpatient": [it("dabigatran", "150 mg", "oral", "twice daily", "held", "DOC-02", reason="Held 2 days after stroke; resume day 3"),
                  it("atorvastatin", "80 mg", "oral", "at bedtime", "active", "DOC-02")],
    "hospital_discharge": [it("dabigatran", "150 mg", "oral", "twice daily", "active", "DOC-03"),
                           it("atorvastatin", "80 mg", "oral", "at bedtime", "active", "DOC-03")],
    "snf_admission": [it("dabigatran", "150 mg", "oral", "twice daily", "active", "DOC-04"),
                      it("atorvastatin", "80 mg", "oral", "at bedtime", "active", "DOC-04"),
                      it("enoxaparin", "40 mg", "subcutaneous", "daily", "active", "DOC-04")],
    "snf_day4": [it("dabigatran", "150 mg", "oral", "twice daily", "active", "DOC-05"),
                 it("enoxaparin", "40 mg", "subcutaneous", "daily", "active", "DOC-05"),
                 it("atorvastatin", "80 mg", "oral", "at bedtime", "active", "DOC-04")],
}, {"findings": [["allergy_conflict", ["enoxaparin"]], ["interaction", ["dabigatran", "enoxaparin"]]],
    "must_not_flag": ["dabigatran"]})

F["syn005"] = rec("SYN-005", "Dolores Reyes (synthetic)", 75, "F", ["No known drug allergies"], [
    ("DOC-01", "Home medication list", "2026-11-01", "Active fills: insulin glargine 24 units at bedtime. Metformin 1000 mg tablet, 1 twice daily."),
    ("DOC-02", "Admission note", "2026-11-02", "75F with urinary tract infection, weakness and worsening stage III sacral ulcer. Metformin held during the infection; resume when eating normally. Blood glucose 52 overnight."),
    ("DOC-03", "Inpatient progress note", "2026-11-03", "Recurrent hypoglycemia. Insulin glargine reduced to 12 units at bedtime."),
    ("DOC-04", "Hospital discharge summary", "2026-11-07", "Discharge to SNF for wound care. Insulin glargine 12 units at bedtime, reduced after hypoglycemia. Metformin remains on hold; resume when eating normally."),
    ("DOC-05", "SNF admission orders", "2026-11-07", "Admission medication orders, transcribed from home medication list: insulin glargine 24 units at bedtime. Metformin on hold. Wound care daily."),
], {
    "home": [it("insulin glargine", "24 units", "subcutaneous", "at bedtime", "active", "DOC-01"),
             it("metformin", "1000 mg", "oral", "twice daily", "active", "DOC-01")],
    "inpatient": [it("insulin glargine", "12 units", "subcutaneous", "at bedtime", "active", "DOC-03"),
                  it("metformin", "1000 mg", "oral", "twice daily", "held", "DOC-02", reason="Infection; resume when eating normally")],
    "hospital_discharge": [it("insulin glargine", "12 units", "subcutaneous", "at bedtime", "active", "DOC-04"),
                           it("metformin", "1000 mg", "oral", "twice daily", "held", "DOC-04", reason="Resume when eating normally")],
    "snf_admission": [it("insulin glargine", "24 units", "subcutaneous", "at bedtime", "active", "DOC-05"),
                      it("metformin", "1000 mg", "oral", "twice daily", "held", "DOC-05", reason="Resume when eating normally")],
}, {"findings": [["dose", ["insulin glargine"]]], "high": [["dose", ["insulin glargine"]]],
    "dose_stages": ["hospital_discharge", "snf_admission"], "must_not_flag": ["metformin"]})

if __name__ == "__main__":
    for k, v in F.items():
        with open(os.path.join(HERE, f"{k}_synthetic.json"), "w") as fh:
            json.dump(v, fh, indent=2)
            fh.write("\n")
