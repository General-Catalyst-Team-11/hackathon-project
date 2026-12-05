"""Lookup tables. Team-set demo values, not clinical guidance; the clinician reviews them."""

# Brand names and formulation words, so the demo never depends on the network.
BRANDS = {
    "toprol xl": "metoprolol", "toprol": "metoprolol", "lopressor": "metoprolol",
    "lovenox": "enoxaparin", "lipitor": "atorvastatin", "glucophage": "metformin",
    "zestril": "lisinopril", "prinivil": "lisinopril", "advil": "ibuprofen", "motrin": "ibuprofen",
    "eliquis": "apixaban", "pradaxa": "dabigatran", "xarelto": "rivaroxaban", "coumadin": "warfarin",
    "lasix": "furosemide", "microzide": "hydrochlorothiazide", "lantus": "insulin glargine",
    "humalog": "insulin lispro", "novolog": "insulin aspart", "roxicodone": "oxycodone",
    "spiriva": "tiotropium", "advair": "fluticasone/salmeterol", "deltasone": "prednisone",
    "fragmin": "dalteparin",
}
SALT_WORDS = {"tartrate", "succinate", "sodium", "potassium", "hydrochloride", "hcl", "er", "xl", "sr",
              "extended", "release", "tablet", "tablets", "oral", "calcium"}

# Drug classes used by the interaction, allergy and duration rules.
CLASSES = {
    "anticoagulant": {"enoxaparin", "heparin", "dalteparin", "apixaban", "rivaroxaban", "dabigatran", "warfarin"},
    "heparin_class": {"enoxaparin", "heparin", "dalteparin"},
    "nsaid": {"ibuprofen", "naproxen", "ketorolac", "diclofenac", "celecoxib", "aspirin"},
    "opioid": {"oxycodone", "hydromorphone", "morphine", "tramadol"},
    "steroid": {"prednisone", "methylprednisolone", "dexamethasone"},
    "insulin": {"insulin glargine", "insulin lispro", "insulin aspart"},
    "diuretic": {"furosemide", "hydrochlorothiazide", "torsemide", "bumetanide"},
}

# Pairs flagged when both are active at the same stage and the pair is new there.
INTERACTIONS = [
    ("nsaid", "anticoagulant", "high", "Together they raise bleeding risk."),
    ("anticoagulant", "anticoagulant", "high", "Two anticoagulants at once raise bleeding risk."),
]

# Allergy text keyword -> drug class it rules out.
ALLERGY_KEYWORDS = {
    "heparin": "heparin_class", "enoxaparin": "heparin_class", "dalteparin": "heparin_class",
    "penicillin": "penicillin", "sulfa": "sulfa",
}

# Severity by finding type, raised to high for anticoagulants and insulin where noted in rules.py.
SEVERITY = {"duplication": "high", "interaction": "high", "allergy_conflict": "high",
            "duration": "medium", "omission": "medium", "dose": "medium"}

# Risk context: a documented diagnosis that makes a finding about this drug class more dangerous.
# Each match raises severity one level and adds the reason, quoting where the diagnosis is documented.
# (drug class, finding types it applies to, condition keywords, reason). Team-set; reviewed and approved by the team clinician Dec 4, 2026.
RISK_CONTEXT = [
    ("opioid", {"duration", "dose", "duplication", "interaction"},
     ["copd", "chronic obstructive", "asthma", "sleep apnea", "respiratory failure", "hypoxemia", "cor pulmonale"],
     "Opioids can slow breathing, and the patient has documented {condition}."),
    ("opioid", {"duration", "dose", "duplication", "interaction"},
     ["fall", "fracture"],
     "Opioids raise fall risk, and the record documents a {condition}."),
    ("anticoagulant", {"duration", "dose", "duplication", "interaction", "allergy_conflict"},
     ["gi bleed", "gastrointestinal bleed", "hemorrhage", "thrombocytopenia"],
     "The patient has documented {condition}, which raises bleeding risk on a blood thinner."),
    ("nsaid", {"interaction", "duration", "dose"},
     ["chronic kidney", "kidney disease", "acute kidney injury", "heart failure"],
     "NSAIDs can worsen kidney function and fluid retention, and the patient has documented {condition}."),
    ("insulin", {"dose", "duplication", "duration"},
     ["hypoglycemia"],
     "The patient has documented {condition}, so an insulin dose error is more dangerous."),
    ("diuretic", {"omission"},
     ["heart failure"],
     "A missing diuretic in a patient with {condition} risks fluid overload and readmission."),
]
SEVERITY_UP = {"info": "low", "low": "medium", "medium": "high", "high": "high"}

# Duration rule scope. None = every drug. Decided Dec 4: a lost opioid stop date is a real
# finding (F9), so the rule covers every drug.
DURATION_CLASSES = None
