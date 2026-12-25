"""Task 01 - IoT Energy Monitoring: validate sensor readings from a CSV file."""
import csv
import hashlib
import math
import platform
import shutil
from datetime import datetime
from pathlib import Path

FOLDER = Path(__file__).resolve().parent
ORIGINAL = FOLDER / "practice-data.csv"      # only ever read, never changed
WORKING = FOLDER / "working-output.csv"
RESULTS = FOLDER / "validation-results.csv"
EVIDENCE = FOLDER / "validation-run.txt"
TESTS = FOLDER / "test-inputs"
FIELDS = ["timestamp", "sensor_id", "watts", "voltage", "status"]
EXPECTED_RECORDS = 160


def check_row(row):
    """Return a list of problems in one record (empty list = valid)."""
    errors = []
    values = {name: (row.get(name) or "").strip() for name in FIELDS}
    for name, value in values.items():
        if not value:
            errors.append(f"{name} is missing")

    stamp = values["timestamp"]
    if stamp:
        try:
            datetime.fromisoformat(stamp)
            if len(stamp) <= 10:             # a date without a time
                errors.append("timestamp has no time")
        except ValueError:
            errors.append("timestamp is not ISO date/time")

    for name in ("watts", "voltage"):
        if values[name]:
            try:
                number = float(values[name])
                if not math.isfinite(number):
                    errors.append(f"{name} is not a finite number")
                elif number < 0:
                    errors.append(f"{name} is negative")
            except ValueError:
                errors.append(f"{name} is not numeric")

    if None in row:                          # more values than headers
        errors.append("row has extra values")
    return errors


def validate_file(path):
    """Return (problem with the whole file or None, list of checked rows)."""
    with open(path, newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        missing = [f for f in FIELDS if f not in (reader.fieldnames or [])]
        if missing:
            return "Missing columns: " + ", ".join(missing), []
        checked = [(row, check_row(row)) for row in reader]
    if not checked:
        return "Empty dataset: no data records", []
    return None, checked


def write_test_file(name, rows):
    TESTS.mkdir(exist_ok=True)
    path = TESTS / name
    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(FIELDS)
        writer.writerows(rows)
    return path


def fingerprint(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    if not ORIGINAL.exists():
        print(f"ERROR: {ORIGINAL.name} not found in {FOLDER}")
        return

    before = fingerprint(ORIGINAL)
    shutil.copyfile(ORIGINAL, WORKING)
    problem, checked = validate_file(WORKING)

    with open(RESULTS, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["record_number", *FIELDS, "result", "errors"])
        for number, (row, errors) in enumerate(checked, start=1):
            writer.writerow([number, *[row.get(f) for f in FIELDS],
                             "INVALID" if errors else "VALID", "; ".join(errors)])

    total = len(checked)
    invalid = sum(1 for _, errors in checked if errors)

    lines = [
        "VALIDATION RUN EVIDENCE",
        f"Run time: {datetime.now().isoformat(timespec='seconds')}",
        f"Python: {platform.python_version()}",
        "",
        "T01 - Normal input (original dataset)",
        f"Expected: {EXPECTED_RECORDS} records processed",
        f"Observed: {total} processed, {total - invalid} valid, {invalid} invalid",
    ]
    if problem:
        lines.append(f"File problem: {problem}")
    lines.append("Outcome: " + ("PASS" if total == EXPECTED_RECORDS else "FAIL"))

    # T02: headers only
    empty_problem, _ = validate_file(write_test_file("empty.csv", []))
    lines += ["", "T02 - Empty input (headers only)",
              "Expected: dataset rejected",
              f"Observed: {empty_problem or 'accepted'}",
              "Outcome: " + ("PASS" if empty_problem else "FAIL")]

    # T03: controlled record with negative watts
    bad_row = ["2026-01-01T10:00:00", "TEST-001", "-1", "230", "test"]
    _, bad = validate_file(write_test_file("negative-watts.csv", [bad_row]))
    reasons = bad[0][1]
    lines += ["", "T03 - Constraint violation (watts = -1)",
              "Expected: record rejected",
              f"Observed: {'; '.join(reasons) or 'accepted'}",
              "Outcome: " + ("PASS" if reasons == ["watts is negative"] else "FAIL")]

    unchanged = before == fingerprint(ORIGINAL)
    lines += ["", f"Original SHA-256: {before}",
              f"Original unchanged: {'YES' if unchanged else 'NO'}"]

    report = "\n".join(lines)
    EVIDENCE.write_text(report + "\n", encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
