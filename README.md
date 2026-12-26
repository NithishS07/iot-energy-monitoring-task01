# Task 02: Generate simulated readings

All data here is synthetic. No real customers, accounts or systems are used.

## Tools and setup
Python 3.8 or later (tested on 3.12.3), standard library only. Run from this folder:

    python simulator.py     # writes output/simulated-readings.csv
    python run_tests.py     # runs tests, rewrites the evidence files

Options: --count, --missing-rate, --seed, --output, --check FILE (flag an existing CSV).

## Workflow
1. Input: input/practice-data.csv (160 rows, 5 fields, no missing values).
2. The simulator takes sensor IDs and the last timestamp from it.
3. It generates 160 new hourly readings (seed 42). Each watts, voltage and status value has a 5% chance of being blanked, to simulate dropouts.
4. It flags missing values and constraint violations.
5. Output: output/simulated-readings.csv (20 rows have at least one missing value).

The preceding task output was not used; the baseline is the supplied practice data.

## Fields
| Field | Meaning |
|---|---|
| timestamp | ISO 8601, UTC |
| sensor_id | Synthetic identifier |
| watts | Power in watts |
| voltage | Voltage, fictional practice value |
| status | open, pending or closed |
| missing_flag | YES if any of the five input fields is blank |
| missing_fields | Names of the blank fields, separated by ; |
| constraint_errors | Rule violations |
| data_source | Marks the data as synthetic |

## Assumptions
- Limits: watts 0-500, voltage 3-12, chosen from the practice data's range.
- One reading per hour, rotating through the sensors.
- Missing values stay blank and are never filled in.
- The simulator does not blank timestamp or sensor_id. --check flags them if blank.

## Validation
See evidence/validation-results.csv and evidence/test-log.txt. Test inputs are in tests/fixtures/.

## Limitations
- Values are uniform random, with no daily load pattern or link between watts and voltage.
- The 3-12 V values are fictional and do not represent mains voltage.
- A skipped timestamp (whole row absent) is not detected.
- Duplicate readings are not detected.
- No live sensor or network connection.
