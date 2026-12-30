import csv
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FIXTURE_FILES = {"estjt": "data/fixtures/estjt/estjt_rates.json",
                 "tgju": "data/fixtures/tgju/tgju_rates.json"}
OUT_CSV = ROOT / "reports/phase-0-rate-extraction.csv"
EVIDENCE = ROOT / "data/processed/rate-extraction-evidence.jsonl"

STALE_AFTER_H = 24
TO_IRR = {"IRR": 1, "IRT": 10}            
KNOWN_UNIT_CODES = {"IRR", "IRT", "USD"}
KNOWN_PER = {"gram", "mesghal", "coin", "ounce", "unit"}
INFO_ONLY_FLAGS = {"date_inferred"}     

def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def parse_dt(s):
    try:
        return datetime.fromisoformat(s) if s else None
    except (TypeError, ValueError):
        return None


def load_fixture(source: str):
    key = source.lower()
    if key not in FIXTURE_FILES:
        raise KeyError(f"unknown source '{source}', choose from {list(FIXTURE_FILES)}")
    path = ROOT / FIXTURE_FILES[key]
    raw = path.read_bytes()
    return json.loads(raw), hashlib.sha256(raw).hexdigest(), path


def build_result(source: str, fx: dict, sha: str, path: Path, r: dict) -> dict:
    flags = []

    value = r.get("value")
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        flags.append("missing_value")
        value = None

    unit_code, per = r.get("unit_code"), r.get("per")
    if unit_code not in KNOWN_UNIT_CODES or per not in KNOWN_PER:
        flags.append("ambiguous_unit")

    source_time = r.get("source_time") or fx.get("source_last_updated")
    t = parse_dt(source_time)
    age_hours = None
    if t is None:
        flags.append("missing_timestamp")
    elif t.tzinfo is None:
        flags.append("timestamp_without_timezone")
    else:
        age_hours = round((utc_now() - t).total_seconds() / 3600, 1)
        if age_hours > STALE_AFTER_H:
            flags.append("stale")
    if fx.get("source_time_date_inferred"):
        flags.append("date_inferred")

    blocking = [f for f in flags if f not in INFO_ONLY_FLAGS]
    return {
        "source": source, "item": r.get("item"), "label_fa": r.get("label_fa"),
        "value": value, "unit_code": unit_code, "per": per,
        "value_irr": value * TO_IRR[unit_code] if value is not None and unit_code in TO_IRR else None,
        "market": r.get("market"), "source_url": fx.get("source_url"),
        "source_time": source_time,
        "retrieved_at": fx.get("created_at"),       
        "served_at": utc_now().isoformat(timespec="seconds"),
        "age_hours": age_hours,
        "mode": "fixture", "synthetic": fx.get("synthetic"),
        "permission_status": fx.get("permission_status"),
        "fixture_id": fx.get("fixture_id"),
        "fixture_path": str(path.relative_to(ROOT)), "fixture_sha256": sha,
        "parse_status": "ok" if not blocking else "+".join(blocking),
        "flags": "|".join(flags),
    }


def extract_all(source: str):
    fx, sha, path = load_fixture(source)
    results = [build_result(source, fx, sha, path, r) for r in fx.get("rates", [])]
    evidence = [{"source": source, "item": r.get("item"), "fixture_sha256": sha,
                 "raw_entry": r} for r in fx.get("rates", [])]
    return results, evidence


def extract_rate(source: str, item: str) -> dict:
    results, _ = extract_all(source)
    for r in results:
        if r["item"] == item:
            return r
    return {"source": source, "item": item, "value": None,
            "parse_status": "not_found", "mode": "fixture"}


def list_items(source: str):
    return [r["item"] for r in extract_all(source)[0]]


def cross_check(all_results):
    by = {(r["source"], r["item"]): r for r in all_results}
    for item in ("gold_18k", "gold_24k", "gold_ounce"):
        a, b = by.get(("estjt", item)), by.get(("tgju", item))
        if not a or not b:
            continue
        va = a["value_irr"] if a["value_irr"] is not None else a["value"]
        vb = b["value_irr"] if b["value_irr"] is not None else b["value"]
        if va and vb:
            print(f"cross-check {item}: estjt={va:,.0f} tgju={vb:,.0f} diff={abs(va-vb)/vb*100:.2f}%")


def main():
    all_results, all_evidence = [], []
    for src in FIXTURE_FILES:
        res, ev = extract_all(src)
        all_results += res
        all_evidence += ev

    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    EVIDENCE.parent.mkdir(parents=True, exist_ok=True)
    with OUT_CSV.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(all_results[0].keys()))
        w.writeheader()
        w.writerows(all_results)
    with EVIDENCE.open("w", encoding="utf-8") as f:
        for e in all_evidence:
            f.write(json.dumps(e, ensure_ascii=False) + "\n")

    for r in all_results:
        print(f"{r['source']:6} {r['item']:15} {r['value']!s:>12} {r['unit_code']}/{r['per']:8} "
              f"age={r['age_hours']}h -> {r['parse_status']}")
    cross_check(all_results)


if __name__ == "__main__":
    if len(sys.argv) == 1:
        main()
    elif len(sys.argv) == 2:
        print(json.dumps({"source": sys.argv[1], "items": list_items(sys.argv[1])},
                         ensure_ascii=False, indent=2))
    else:
        print(json.dumps(extract_rate(sys.argv[1], sys.argv[2]), ensure_ascii=False, indent=2))