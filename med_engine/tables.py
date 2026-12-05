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

# Duration rule scope. None = every drug. OPEN DECISION for the clinician: oxycodone's 5-day
# supply is also lost at SNF admission. Set to {"anticoagulant", "steroid"} to limit the rule.
DURATION_CLASSES = None
