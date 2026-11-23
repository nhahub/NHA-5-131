import json, sys
from db import run_query
from test_set import TEST_SET
from holdout_set import HOLDOUT_SET

results = json.load(open(sys.argv[1]))
gold_by_q = {q: sql for _, q, sql in TEST_SET + HOLDOUT_SET}

def preview(sql):
    try:
        df = run_query(sql)
        return f"{len(df)} rows, first: {df.iloc[0].tolist() if len(df) else 'EMPTY'}"
    except Exception as e:
        return f"ERROR {str(e)[:100]}"

for i, r in enumerate(results, start=1):
    if r["correct"]:
        continue
    print("=" * 70)
    print(f"{i} [{r['level']}] {r['question']}")
    print("MODEL SQL:", " ".join(r["sql"].split())[:500])
    print("MODEL ->", preview(r["sql"]) if r["sql"] else "no sql")
    print("GOLD  ->", preview(gold_by_q[r["question"]]))