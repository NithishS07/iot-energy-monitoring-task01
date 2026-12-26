"""Simulated energy-meter readings with missing-value flags. Standard library only."""
import argparse, csv, random, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

FIELDS = ["timestamp", "sensor_id", "watts", "voltage", "status"]
EXTRA = ["missing_flag", "missing_fields", "constraint_errors", "data_source"]
STATUSES = {"open", "pending", "closed"}
LIMITS = {"watts": (0, 500), "voltage": (3, 12)}  # assumed from the practice data
TS = "%Y-%m-%dT%H:%M:%SZ"


def read_rows(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        absent = [c for c in FIELDS if c not in (reader.fieldnames or [])]
        if absent:
            raise ValueError(f"{path}: empty file or missing columns {absent}")
        rows = list(reader)
    if not rows:
        raise ValueError(f"{path}: no data rows")
    return rows


def flag(row, source):
    """Add flag columns. Original values are never changed or filled in."""
    values = {k: (row.get(k) or "").strip() for k in FIELDS}
    missing = [k for k, v in values.items() if not v]
    errors = []
    if values["timestamp"]:
        try:
            datetime.strptime(values["timestamp"], TS)
        except ValueError:
            errors.append("bad_timestamp")
    for name, (low, high) in LIMITS.items():
        if values[name]:
            try:
                if not low <= float(values[name]) <= high:
                    errors.append(f"{name}_out_of_range")
            except ValueError:
                errors.append(f"{name}_not_numeric")
    if values["status"] and values["status"] not in STATUSES:
        errors.append("unknown_status")
    return {**values, "missing_flag": "YES" if missing else "NO",
            "missing_fields": ";".join(missing),
            "constraint_errors": ";".join(errors), "data_source": source}


def simulate(baseline, count, missing_rate, seed):
    if count < 1 or not 0 <= missing_rate <= 1:
        raise ValueError("count must be >= 1 and missing-rate between 0 and 1")
    rng = random.Random(seed)
    sensors = sorted({r["sensor_id"] for r in baseline})
    last = max(datetime.strptime(r["timestamp"], TS) for r in baseline)
    rows = []
    for i in range(count):
        row = {"timestamp": (last + timedelta(hours=i + 1)).strftime(TS),
               "sensor_id": sensors[i % len(sensors)],
               "watts": str(rng.randint(20, 497)),
               "voltage": str(rng.randint(3, 12)),
               "status": rng.choice(sorted(STATUSES))}
        for name in ("watts", "voltage", "status"):
            if rng.random() < missing_rate:
                row[name] = ""
        rows.append(flag(row, "synthetic-simulated"))
    return rows


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--baseline", default="input/practice-data.csv")
    p.add_argument("--check", help="only flag an existing CSV, without simulating")
    p.add_argument("--output", default="output/simulated-readings.csv")
    p.add_argument("--count", type=int, default=160)
    p.add_argument("--missing-rate", type=float, default=0.05)
    p.add_argument("--seed", type=int, default=42)
    a = p.parse_args()
    try:
        if a.check:
            rows = [flag(r, "synthetic-checked") for r in read_rows(a.check)]
        else:
            rows = simulate(read_rows(a.baseline), a.count, a.missing_rate, a.seed)
    except (OSError, ValueError) as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 2
    Path(a.output).parent.mkdir(parents=True, exist_ok=True)
    with open(a.output, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS + EXTRA)
        w.writeheader()
        w.writerows(rows)
    print(f"rows={len(rows)} missing_rows={sum(r['missing_flag'] == 'YES' for r in rows)} "
          f"constraint_rows={sum(bool(r['constraint_errors']) for r in rows)} output={a.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
