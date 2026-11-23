import json, glob, os
from test_set import TEST_SET
from holdout_set import HOLDOUT_SET
from grader import grade, grade_lenient

gold_by_q = {q: sql for _, q, sql in TEST_SET + HOLDOUT_SET}
rows = []
for path in sorted(glob.glob("results/*.json")):
    name = os.path.basename(path)[:-5]
    if "zero_shot" in name:          # old file from before the test-set fixes
        continue
    results = json.load(open(path))
    strict = lenient = 0
    for r in results:
        gold = gold_by_q.get(r["question"])
        if gold is None or not r["sql"]:
            continue
        strict += grade(r["sql"], gold)[0]
        lenient += grade_lenient(r["sql"], gold)[0]
    rows.append((name, strict, lenient, len(results)))

print(f"{'run':30s} strict   lenient")
for name, s, l, n in rows:
    print(f"{name:30s} {s:2d}/{n}    {l:2d}/{n}")