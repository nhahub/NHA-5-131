import sqlglot
from sqlglot import exp

ALL_TABLES = {"customers", "sellers", "orders", "order_items",
              "order_payments", "order_reviews", "products"}

# Role rules (local replacement for Cognito + Lake Formation)
ROLES = {
    "admin":   {"tables": ALL_TABLES, "blocked_columns": set()},
    "analyst": {"tables": ALL_TABLES - {"order_payments"},
                "blocked_columns": {"customer_zip_code_prefix", "seller_zip_code_prefix"}},
    "viewer":  {"tables": {"orders", "order_items", "products", "order_reviews"},
                "blocked_columns": set()},
}

def _types(*names):
    return tuple(getattr(exp, n) for n in names if hasattr(exp, n))

DANGEROUS = _types("Insert", "Update", "Delete", "Drop", "Create", "Alter", "Command",
                   "Copy", "Merge", "Use", "Set", "Attach", "Detach", "Pragma",
                   "Transaction", "Commit", "Rollback")
SET_OPS = _types("Union", "Intersect", "Except", "SetOperation")

def validate(sql, role="analyst"):
    """Return (ok, reason). Checks one query before it is allowed to run."""
    if role not in ROLES:
        return False, f"unknown role: {role}"
    rules = ROLES[role]

    try:
        statements = [s for s in sqlglot.parse(sql, read="duckdb") if s is not None]
    except Exception as e:
        return False, f"cannot parse SQL: {str(e)[:80]}"
    if len(statements) != 1:
        return False, "exactly one statement is allowed"
    tree = statements[0]

    if not isinstance(tree, (exp.Select,) + SET_OPS):
        return False, "only SELECT queries are allowed"
    if DANGEROUS and tree.find(*DANGEROUS):
        return False, "write or admin statement found inside the query"

    # Tables: allow-list, no table functions, no schema or system tables
    cte_names = {c.alias_or_name.lower() for c in tree.find_all(exp.CTE)}
    for t in tree.find_all(exp.Table):
        if not isinstance(t.this, exp.Identifier):
            return False, "table functions are not allowed"
        if t.args.get("db") or t.args.get("catalog"):
            return False, "schema-qualified or system tables are not allowed"
        name = t.name.lower()
        if name in cte_names:
            continue
        if name not in rules["tables"]:
            return False, f"table not allowed for role {role}: {name}"

    # Functions that read files
    for f in tree.find_all(exp.Anonymous):
        if f.name.lower().startswith("read_") or f.name.lower() in {"glob", "sniff_csv"}:
            return False, f"function not allowed: {f.name}"

    # Blocked columns (and SELECT * when a role has blocked columns)
    blocked = rules["blocked_columns"]
    if blocked:
        for col in tree.find_all(exp.Column):
            if col.name.lower() in blocked:
                return False, f"column not allowed for role {role}: {col.name}"
        for star in tree.find_all(exp.Star):
            if not isinstance(star.parent, exp.Count):      # COUNT(*) is fine
                return False, f"SELECT * is not allowed for role {role}; list the columns"

    return True, "ok"