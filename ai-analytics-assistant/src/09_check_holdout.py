from db import run_query
from holdout_set import HOLDOUT_SET

print(f"{len(HOLDOUT_SET)} questions\n")
for i, (level, question, sql) in enumerate(HOLDOUT_SET, start=1):
    try:
        df = run_query(sql)
        first = df.iloc[0].tolist() if len(df) else "EMPTY"
        print(f"{i:2d} [{level:6s}] rows={len(df):3d}  first={first}  | {question}")
    except Exception as e:
        print(f"{i:2d} [{level:6s}] ERROR: {e}  | {question}")