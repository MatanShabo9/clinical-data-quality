import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from clinical_dq import generate, validate, clean, run

def test_validation_catches_dirt():
    issues, completeness = validate(generate(400))
    assert issues["duplicate_visit"] == 1
    assert issues["missing_bmi"] == 1 and issues["range_systolic_bp"] == 1
    assert issues["future_visit"] == 1 and issues["range_age"] == 1
    assert completeness["bmi"] < 100

def test_clean_output_valid():
    kept = clean(generate(400))
    assert all(0 <= r["age"] <= 120 and r["bmi"] is not None for r in kept)
    assert len({r["visit_id"] for r in kept}) == len(kept)

def test_run():
    rep = run("/tmp/clinical_test.db", 400)
    assert rep["clean_rows"] < rep["raw_rows"]
    assert rep["summary"]["visits_by_department"]

if __name__ == "__main__":
    test_validation_catches_dirt(); test_clean_output_valid(); test_run(); print("ok")
