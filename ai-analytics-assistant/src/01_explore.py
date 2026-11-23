
import pandas as pd
from pathlib import Path

raw = Path("data/raw")

for f in sorted(raw.glob("*.csv")):
    df = pd.read_csv(f)
    print("=" * 60)
    print(f.name, "->", df.shape[0], "rows,", df.shape[1], "columns")
    print(list(df.columns))
    nulls = df.isna().sum()
    nulls = nulls[nulls > 0]
    print("Missing values:", dict(nulls) if len(nulls) else "none")
    print("Duplicate rows:", df.duplicated().sum())
