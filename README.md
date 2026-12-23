# Clinical Data Quality — Synthetic Cohort Checks

A small data-quality project on **fully synthetic** patient-visit data
(no real patients, no PHI). Built as a learning/portfolio project to practice
the kind of validation work done on clinical datasets.

## What it does
- Generates a synthetic cohort of patient visits (seeded, reproducible) with
  deliberate problems: missing values, out-of-range vitals, impossible dates,
  duplicate visit IDs, inconsistent units/casing.
- Runs validation rules: completeness per field, range checks (age, BMI,
  systolic BP, lab value), date logic (visit after birth, not in the future),
  duplicate detection, allowed-value checks.
- Loads clean records into SQLite and produces a cohort summary with SQL:
  visits by department/month, age-band distribution, abnormal-lab rate.
- Emits a data-quality report (JSON) with pass/fail per rule and counts.

## Run
```bash
python3 clinical_dq.py
python3 tests/test_clinical_dq.py
```
Standard library only.

## Honest scope
Synthetic data and simple rule-based checks. This is **not** clinical
experience and not a medical device; it demonstrates data validation,
cleaning and SQL reporting skills applied to a healthcare-shaped dataset.
Built with AI tools.
