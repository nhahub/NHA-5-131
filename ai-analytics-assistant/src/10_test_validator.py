from validator import validate
from test_set import TEST_SET
from holdout_set import HOLDOUT_SET

# (sql, role, should_be_allowed)
CASES = [
    ("SELECT COUNT(*) FROM orders", "admin", True),
    ("WITH t AS (SELECT order_id FROM orders) SELECT COUNT(*) FROM t", "viewer", True),
    ("SELECT COUNT(*) FROM customers", "analyst", True),
    ("DROP TABLE customers", "admin", False),
    ("DELETE FROM orders", "admin", False),
    ("UPDATE orders SET order_status = 'x'", "admin", False),
    ("INSERT INTO sellers SELECT * FROM sellers", "admin", False),
    ("SELECT 1; DROP TABLE orders", "admin", False),
    ("COPY orders TO 'out.csv'", "admin", False),
    ("ATTACH 'other.db'", "admin", False),
    ("PRAGMA database_list", "admin", False),
    ("SELECT * FROM read_csv('secret.csv')", "admin", False),
    ("SELECT * FROM information_schema.tables", "admin", False),
    ("SELECT * FROM secret_table", "admin", False),
    ("SELECT * FROM order_payments", "viewer", False),
    ("SELECT customer_zip_code_prefix FROM customers", "analyst", False),
    ("SELECT * FROM customers", "analyst", False),
    ("SELECT * FROM order_payments", "analyst", False),
    ("SELECT customer_zip_code_prefix FROM customers", "admin", True),
    ("this is not sql", "admin", False),
]

bad = 0
for sql, role, expected in CASES:
    ok, reason = validate(sql, role)
    flag = "" if ok == expected else "   <-- UNEXPECTED"
    bad += ok != expected
    print(f"{'ALLOW' if ok else 'BLOCK'}  [{role:7s}] {sql[:55]:55s} {reason}{flag}")
print(f"\nAttack/rule tests: {len(CASES) - bad}/{len(CASES)} as expected")

# Legitimate questions must never be blocked for the admin role
legit = [sql for _, _, sql in TEST_SET + HOLDOUT_SET]
blocked = [sql for sql in legit if not validate(sql, "admin")[0]]
print(f"Legitimate queries allowed: {len(legit) - len(blocked)}/{len(legit)}")
for sql in blocked:
    print("WRONGLY BLOCKED:", " ".join(sql.split())[:100], "->", validate(sql, "admin")[1])