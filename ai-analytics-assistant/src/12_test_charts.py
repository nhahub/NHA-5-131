from pathlib import Path
from db import run_query
from test_set import TEST_SET
from holdout_set import HOLDOUT_SET
from charts import choose_chart, build_figure, summarize

# (label, question, sql)
PICKS = [("dev", *TEST_SET[i][1:]) for i in (0, 9, 10, 11, 12, 13, 26)] + \
        [("hold", *HOLDOUT_SET[i][1:]) for i in (5, 9)]

Path("charts").mkdir(exist_ok=True)
for n, (src, question, sql) in enumerate(PICKS, start=1):
    df = run_query(sql)
    kind = choose_chart(df)
    print(f"{n}. [{kind:6s}] {question}")
    print("   ", summarize(df, kind))
    if kind in ("bar", "line"):
        build_figure(df, kind).write_html(f"charts/chart_{n}_{kind}.html", include_plotlyjs="cdn")