"""Synthetic clinical data-quality checks: generate -> validate -> load -> summarize."""
import os, random, sqlite3, sys
from collections import Counter
from datetime import date, timedelta

DEPARTMENTS = ["Cardiology", "Neurology", "Orthopedics", "Internal", "Pediatrics"]

def generate(n=1500, seed=7):
    rng = random.Random(seed); rows = []
    for i in range(n):
        birth = date(rng.randint(1940, 2020), rng.randint(1,12), rng.randint(1,28))
        visit = date(2026,1,1) + timedelta(days=rng.randint(0,334))
        age = visit.year - birth.year
        rows.append({"visit_id": f"V{i:05d}", "patient_id": f"P{rng.randint(1,600):04d}",
          "birth_date": birth.isoformat(), "visit_date": visit.isoformat(),
          "department": rng.choice(DEPARTMENTS), "age": age,
          "bmi": round(rng.uniform(17, 38), 1),
          "systolic_bp": rng.randint(95, 165),
          "lab_value": round(rng.gauss(100, 18), 1)})
    rows += [dict(rows[0])]                                  # duplicate visit
    rows[1] = {**rows[1], "bmi": None}                       # missing
    rows[2] = {**rows[2], "systolic_bp": 320}                # out of range
    rows[3] = {**rows[3], "visit_date": "2027-06-01"}        # future visit
    rows[4] = {**rows[4], "department": "cardiology"}        # casing
    rows[5] = {**rows[5], "age": -3}                         # impossible age
    return rows

RANGES = {"age": (0, 120), "bmi": (10, 70), "systolic_bp": (60, 260), "lab_value": (20, 300)}

def validate(rows, today=date(2026,12,31)):
    issues, seen = Counter(), set()
    for r in rows:
        if r["visit_id"] in seen: issues["duplicate_visit"] += 1
        seen.add(r["visit_id"])
        for f,(lo,hi) in RANGES.items():
            if r.get(f) is None: issues[f"missing_{f}"] += 1
            elif not lo <= r[f] <= hi: issues[f"range_{f}"] += 1
        if date.fromisoformat(r["visit_date"]) > today: issues["future_visit"] += 1
        if r["department"] not in DEPARTMENTS: issues["bad_department"] += 1
    completeness = {f: round(100*sum(r.get(f) is not None for r in rows)/len(rows),2)
                    for f in RANGES}
    return dict(issues), completeness

def clean(rows):
    seen, out = set(), []
    for r in rows:
        if r["visit_id"] in seen: continue
        seen.add(r["visit_id"])
        r = {**r, "department": r["department"].strip().title()}
        if any(r.get(f) is None or not lo <= r[f] <= hi for f,(lo,hi) in RANGES.items()): continue
        if date.fromisoformat(r["visit_date"]) > date(2026,12,31): continue
        out.append(r)
    return out

def summarize(rows, db_path="data/clinical.db"):
    os.makedirs(os.path.dirname(db_path) or ".", exist_ok=True)
    con = sqlite3.connect(db_path)
    con.execute("DROP TABLE IF EXISTS visits")
    con.execute("""CREATE TABLE visits(visit_id TEXT PRIMARY KEY, patient_id TEXT,
      visit_date TEXT, department TEXT, age INTEGER, bmi REAL, systolic_bp INTEGER, lab_value REAL)""")
    con.executemany("INSERT INTO visits VALUES (?,?,?,?,?,?,?,?)",
      [(r["visit_id"],r["patient_id"],r["visit_date"],r["department"],r["age"],r["bmi"],
        r["systolic_bp"],r["lab_value"]) for r in rows])
    con.commit()
    q = {
     "visits_by_department": "SELECT department, COUNT(*) FROM visits GROUP BY 1 ORDER BY 2 DESC",
     "age_bands": """SELECT CASE WHEN age<18 THEN '0-17' WHEN age<45 THEN '18-44'
        WHEN age<65 THEN '45-64' ELSE '65+' END, COUNT(*) FROM visits GROUP BY 1 ORDER BY 1""",
     "abnormal_lab_pct": "SELECT ROUND(100.0*AVG(lab_value>140),2) FROM visits",
     "avg_bmi_by_department": "SELECT department, ROUND(AVG(bmi),1) FROM visits GROUP BY 1 ORDER BY 2 DESC",
    }
    out = {k: con.execute(v).fetchall() for k,v in q.items()}; con.close(); return out

def run(db_path="data/clinical.db", n=1500):
    rows = generate(n); issues, completeness = validate(rows)
    kept = clean(rows)
    return {"raw_rows": len(rows), "clean_rows": len(kept), "issues": issues,
            "completeness_pct": completeness, "summary": summarize(kept, db_path)}

if __name__ == "__main__":
    import json; print(json.dumps(run(sys.argv[1] if len(sys.argv)>1 else "data/clinical.db"), indent=2))
