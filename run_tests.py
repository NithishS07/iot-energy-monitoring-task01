"""Run the validation cases and record what was actually observed."""
import csv, subprocess, sys
from pathlib import Path

log = []

def run(*args):
    cmd = [sys.executable, "simulator.py", *args]
    r = subprocess.run(cmd, capture_output=True, text=True)
    text = (r.stdout + r.stderr).strip()
    log.append(f"$ python simulator.py {' '.join(args)}\n{text}\nexit={r.returncode}\n")
    return r.returncode, text

def rows(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))

results = []
def record(tid, case, expected, observed, ok):
    results.append([tid, case, expected, observed, "PASS" if ok else "FAIL",
                    f"evidence/test-log.txt ({tid})"])
    log.append(f"{tid} {'PASS' if ok else 'FAIL'}: {observed}\n" + "-" * 60)

code, _ = run()
d = rows("output/simulated-readings.csv")
blank = [r for r in d if not all(r[k] for k in ("watts", "voltage", "status"))]
yes = [r for r in d if r["missing_flag"] == "YES"]
record("T01", "Normal input", "exit 0; 160 timestamped rows; exactly the rows with blanks are flagged",
       f"exit {code}; {len(d)} rows; {len(blank)} with blanks; {len(yes)} flagged",
       code == 0 and len(d) == 160 and blank == yes and len(yes) > 0)

code, _ = run("--check", "tests/fixtures/missing-values.csv", "--output", "output/test-missing.csv")
got = [r["missing_fields"] for r in rows("output/test-missing.csv")]
record("T02a", "Missing values", "watts, then voltage;status flagged; blanks kept",
       f"exit {code}; flagged {got}", code == 0 and got == ["watts", "voltage;status"])

Path("output/test-empty.csv").unlink(missing_ok=True)
code, text = run("--check", "tests/fixtures/empty.csv", "--output", "output/test-empty.csv")
made = Path("output/test-empty.csv").exists()
record("T02b", "Empty input", "exit 2 with error; no output file",
       f"exit {code}; {text}; output created: {made}", code == 2 and not made)

code, _ = run("--check", "tests/fixtures/violation.csv", "--output", "output/test-violation.csv")
got = [r["constraint_errors"] for r in rows("output/test-violation.csv")]
record("T03", "Constraint violation (watts 0-500, voltage 3-12)", "watts and voltage out of range flagged",
       f"exit {code}; {got}", code == 0 and got == ["watts_out_of_range", "voltage_out_of_range"])

first = Path("output/simulated-readings.csv").read_bytes()
run()
same = first == Path("output/simulated-readings.csv").read_bytes()
record("T04", "Reproducibility (seed 42)", "second run gives identical file", f"identical: {same}", same)

with open("evidence/validation-results.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["test_id", "test_case", "expected", "observed", "pass_fail", "evidence"])
    w.writerows(results)
Path("evidence/test-log.txt").write_text("\n".join(log))
for r in results:
    print(r[0], r[4], r[3])
