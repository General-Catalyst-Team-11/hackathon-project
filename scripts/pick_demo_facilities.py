"""List candidate real CMS facilities for the demo's Facility A, B and C.

Usage:
    python3 scripts/pick_demo_facilities.py --role A [--county Kings]
    python3 scripts/pick_demo_facilities.py --role BC --near <ccn of Facility A> [--miles 10]

Role A (planned SNF, should be flagged): adjusted RN hours in the bottom quarter
of NYC metro facilities, plus at least one outcome or safety signal.
Role BC (alternatives): no hard flags, RN hours at or above the metro median,
4 or 5 stars overall, preventable readmissions not worse than national.

Thresholds are team-set demo values, not clinical standards. Standard library only.
"""
import argparse
import csv
import math
import os
import statistics

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data", "cms", "snf_nyc_metro.csv")
WORSE = "Worse than the National Rate"


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def miles(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (num(a["latitude"]), num(a["longitude"]), num(b["latitude"]), num(b["longitude"])))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 3958.8 * 2 * math.asin(math.sqrt(h))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--role", choices=["A", "BC"], required=True)
    ap.add_argument("--county", help="countyparish value, e.g. Kings, Queens, Bergen")
    ap.add_argument("--near", help="CCN to measure distance from (use Facility A's CCN for role BC)")
    ap.add_argument("--miles", type=float, default=10.0)
    args = ap.parse_args()

    rows = list(csv.DictReader(open(DATA)))
    rn = [num(r["adjusted_rn_staffing_hours_per_resident_per_day"]) for r in rows]
    rn = sorted(x for x in rn if x is not None)
    q1 = statistics.quantiles(rn, n=4)[0]
    med = statistics.median(rn)
    print(f"Metro adjusted RN hours per resident day: bottom quarter < {q1:.2f}, median {med:.2f}\n")

    anchor = next((r for r in rows if r["cms_certification_number_ccn"] == args.near), None) if args.near else None
    out = []
    for r in rows:
        if args.county and r["countyparish"] != args.county:
            continue
        r_rn = num(r["adjusted_rn_staffing_hours_per_resident_per_day"])
        if r_rn is None:
            continue
        hard = r["abuse_icon"] == "Y" or r["special_focus_status"] in ("SFF", "SFF Candidate") or r["overall_rating"] == "1"
        signals = [s for s, on in [
            ("readmissions worse", r["qrp_ppr_vs_national"] == WORSE),
            ("infections worse", r["qrp_hai_vs_national"] == WORSE),
            ("discharge to community worse", r["qrp_dtc_vs_national"] == WORSE),
            ("overall <= 2 stars", r["overall_rating"] in ("1", "2")),
            ("hard flag", hard),
        ] if on]
        if args.role == "A":
            if r_rn < q1 and signals:
                out.append((len(signals) * -1, r, r_rn, signals))
        else:
            if (not hard and r_rn >= med and r["overall_rating"] in ("4", "5")
                    and r["qrp_ppr_vs_national"] != WORSE):
                d = miles(anchor, r) if anchor else None
                if anchor and (d is None or d > args.miles or r is anchor):
                    continue
                out.append((d if d is not None else -r_rn, r, r_rn, [f"{d:.1f} mi" if d is not None else ""]))

    out.sort(key=lambda t: t[0])
    for _, r, r_rn, notes in out[:15]:
        print(f'{r["cms_certification_number_ccn"]} | {r["countyparish"]:<11} | {r["overall_rating"]} stars | '
              f'RN {r_rn:.2f} | readmit {r["qrp_ppr_vs_national"][:24]:<24} | {", ".join(n for n in notes if n)} | {r["provider_name"][:38]}')
    print(f"\n{len(out)} candidates. Names are real: cite CMS and the measurement period when showing them.")


if __name__ == "__main__":
    main()
