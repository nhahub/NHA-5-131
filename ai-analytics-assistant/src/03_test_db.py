from db import get_schema_text, run_query

print(get_schema_text())

print(run_query("""
    SELECT p.product_category, ROUND(SUM(i.price), 2) AS revenue
    FROM order_items i JOIN products p ON i.product_id = p.product_id
    GROUP BY p.product_category ORDER BY revenue DESC LIMIT 5
"""))

print(run_query("SELECT order_status, COUNT(*) AS n FROM orders GROUP BY order_status ORDER BY n DESC"))

try:
    run_query("DROP TABLE customers")
except Exception as e:
    print("Write blocked, as expected:", type(e).__name__)