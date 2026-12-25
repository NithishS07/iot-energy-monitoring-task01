# IoT Energy Monitoring: Map Sensor Flow (Task 01)

SWYNEX Technologies IoT internship. All data is synthetic.

![Architecture](architecture.png)

## Objective

- Map the path of an energy sensor reading from sensor to storage and display, and validate the supplied practice data. This is a simulated, fictional practice case.

## Tools

- Python (standard library only) and Visual Studio Code. Author setup: Windows 11, Python 3.13.3. The packaged evidence was generated with Python 3.12.3 on Linux; validation-run.txt records the version used for the latest run.

## Data flow

- 1. Sensor: simulated; no hardware is connected.
- 2. CSV input: practice-data.csv holds synthetic readings and is only read.
- 3. Validation: sensor_validation.py copies the original to working-output.csv and checks the copy.
- 4. Storage: working-output.csv and validation-results.csv.
- 5. Display: terminal summary, also saved to validation-run.txt.

## Inputs

- 160 records, 5 fields: timestamp (ISO date/time), sensor_id (synthetic text identifier), watts (W), voltage (voltage; the dictionary names no unit symbol), status (fictional).
- The supplied data has 8 sensor IDs with 20 records each, watts from 20 to 497, voltage from 3 to 12, and statuses open, pending and closed. No blank values or duplicate rows were found.
- mock-input.json (160 records) holds the same values as the CSV. It was not used as script input.

## Assumptions

- All five values are required. A blank value is reported, never filled.
- timestamp must be a valid ISO date and time.
- watts and voltage must be finite, non-negative numbers. No upper limits are invented.
- sensor_id is kept as text. Any non-empty status is accepted because no permitted list is defined.

## Setup and steps

- 1. Put sensor_validation.py and practice-data.csv in one folder.
- 2. Open the folder in VS Code and run: python sensor_validation.py
- 3. Read the terminal summary, then check validation-results.csv and validation-run.txt.

## Changes to the data

- None. working-output.csv is an exact copy of the original. Validation flags are written to validation-results.csv. T02 and T03 use separate synthetic files in test-inputs.

## Limitations

- The sensor is simulated; there is no live data, database or dashboard.
- The script processes one CSV per run and overwrites earlier output files.
- Validation checks format and sign only. It does not check physical plausibility, calibration, duplicates, time order or time gaps.
- The values are fictional and should not be used for real energy conclusions.

## Files

- practice-data.csv: original input
- working-output.csv: working copy
- validation-results.csv: result for every record
- validation-template.csv: completed test record
- validation-run.txt: run evidence
- test-inputs/: synthetic T02 and T03 inputs
- architecture.png: architecture diagram
- data-dictionary.csv: supplied field definitions
- sensor_validation.py: validation script

## Test results

| Test | Expected | Observed | Result |
|---|---|---|---|
| T01 Normal input | All 160 records processed; report valid and invalid counts | 160 processed, 160 valid, 0 invalid | PASS |
| T02 Missing or empty input | Headers-only CSV is rejected | Empty dataset: no data records | PASS |
| T03 Constraint violation | Record with watts = -1 is rejected | watts is negative | PASS |
