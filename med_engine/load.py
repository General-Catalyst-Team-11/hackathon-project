import json

STAGES = ["home", "inpatient", "hospital_discharge", "snf_admission", "snf_day4"]


def load(path):
    with open(path) as f:
        return prepare(json.load(f))


def prepare(record):
    return {**record,
            "_docs": {d["id"]: d for d in record.get("documents", [])},
            "_stages": [s for s in STAGES if s in record.get("medication_lists", {})]}


if __name__ == "__main__":
    import sys
    r = load(sys.argv[1] if len(sys.argv) > 1 else "data/synthetic/patient_record.json")
    for s in r["_stages"]:
        items = r["medication_lists"][s]
        print(f"{s:<20} {len(items)}  {', '.join(i['drug'] for i in items)}")
