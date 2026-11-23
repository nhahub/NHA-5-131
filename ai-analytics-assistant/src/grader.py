from db import run_query
from itertools import permutations

def _cell(v):
    if v is None or (isinstance(v, float) and v != v):
        return "NULL"
    try:
        return str(round(float(v), 2))   # numbers: compare rounded to 2 decimals
    except (TypeError, ValueError):
        return str(v)

def _signature(df):
    rows = [tuple(_cell(v) for v in row) for row in df.itertuples(index=False)]
    return sorted(rows)                  # row order does not matter

def grade(pred_sql, gold_sql):
    """Return (is_correct, reason)."""
    gold = run_query(gold_sql, max_rows=100000)
    try:
        pred = run_query(pred_sql, max_rows=100000)
    except Exception as e:
        return False, f"SQL error: {str(e)[:100]}"
    if _signature(pred) == _signature(gold):
        return True, "correct"
    return False, "wrong result"



def grade_lenient(pred_sql, gold_sql):
    """Correct if the gold columns appear in the prediction (extra columns allowed)."""
    gold = run_query(gold_sql, max_rows=100000)
    try:
        pred = run_query(pred_sql, max_rows=100000)
    except Exception as e:
        return False, f"SQL error: {str(e)[:100]}"
    k, n = gold.shape[1], pred.shape[1]
    if len(pred) != len(gold) or n < k or n > 8:
        return False, "wrong result"
    target = _signature(gold)
    for cols in permutations(range(n), k):
        if _signature(pred.iloc[:, list(cols)]) == target:
            return True, "correct"
    return False, "wrong result"