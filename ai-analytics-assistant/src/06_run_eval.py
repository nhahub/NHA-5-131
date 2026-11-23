import sys, time, json
from pathlib import Path
import ollama
from llm import generate_sql, EXAMPLES
from grader import grade, grade_lenient
from test_set import TEST_SET as DEV_SET
from holdout_set import HOLDOUT_SET

dev_q = {q for _, q, _ in DEV_SET}
hold_q = {q for _, q, _ in HOLDOUT_SET}
ex_q = {q for q, _ in EXAMPLES}
assert not ex_q & dev_q, "an example leaked into the dev set!"
assert not ex_q & hold_q, "an example leaked into the hold-out set!"
assert not dev_q & hold_q, "dev and hold-out sets overlap!"

model = sys.argv[1]
version = sys.argv[2] if len(sys.argv) > 2 else "v0"
which = sys.argv[3] if len(sys.argv) > 3 else "dev"      # dev or holdout
QUESTIONS = HOLDOUT_SET if which == "holdout" else DEV_SET
n = int(sys.argv[4]) if len(sys.argv) > 4 else len(QUESTIONS)
tag = version if which == "dev" else f"{version}_holdout"

generate_sql("How many orders are there?", model, version)   # warm-up, not counted

results = []
for i, (level, question, gold) in enumerate(QUESTIONS[:n], start=1):
    start = time.time()
    try:
        sql = generate_sql(question, model, version)
        ok, reason = grade(sql, gold)
        lenient = grade_lenient(sql, gold)[0]
    except Exception as e:
        sql, ok, lenient, reason = "", False, False, f"error: {str(e)[:80]}"
    secs = time.time() - start
    results.append({"level": level, "question": question, "sql": sql, "correct": ok,
                    "lenient": lenient, "reason": reason, "seconds": round(secs, 1)})
    mark = "OK " if ok else ("OK*" if lenient else "BAD")     # OK* = right only under the lenient metric
    print(f"{i:2d} [{level:6s}] {mark} {secs:5.1f}s  {reason[:45]:45s} | {question}")

print("\n=== SUMMARY:", model, tag, "===")
for level in ["easy", "medium", "hard"]:
    rs = [r for r in results if r["level"] == level]
    if rs:
        print(f"{level:6s}: strict {sum(r['correct'] for r in rs)}/{len(rs)}   lenient {sum(r['lenient'] for r in rs)}/{len(rs)}")
print(f"TOTAL : strict {sum(r['correct'] for r in results)}/{len(results)}   lenient {sum(r['lenient'] for r in results)}/{len(results)}")
print(f"Avg time per question: {sum(r['seconds'] for r in results)/len(results):.1f}s")

Path("results").mkdir(exist_ok=True)
safe = model.replace(":", "_").replace("/", "_")
Path(f"results/{safe}_{tag}.json").write_text(json.dumps(results, indent=2))

try:
    ollama.generate(model=model, prompt="", keep_alive=0)    # unload the model, free your RAM
except Exception:
    pass