import duckdb
import pandas as pd
import threading

DB_PATH = "data/analytics.duckdb"

RELATIONSHIPS = """-- Relationships (join paths):
-- orders.customer_id = customers.customer_id
-- order_items.order_id = orders.order_id
-- order_items.product_id = products.product_id
-- order_items.seller_id = sellers.seller_id
-- order_payments.order_id = orders.order_id
-- order_reviews.order_id = orders.order_id
-- Notes:
-- customer_id is a new id for every order. To count real customers use customer_unique_id.
-- Sales/revenue = SUM(order_items.price). freight_value is the shipping cost.
-- order_status values: delivered, shipped, canceled, unavailable, invoiced, processing, created, approved.
-- Use orders.order_purchase_timestamp for dates (month, year) of an order.
-- product_category is in English (e.g. health_beauty, toys, bed_bath_table).
"""

def connect():
    return duckdb.connect(
        DB_PATH,
        read_only=True,
        config={"memory_limit": "2GB", "threads": 2}
    )

def get_schema_text():
    con = connect()
    rows = con.execute("""
        SELECT table_name, column_name, data_type
        FROM information_schema.columns
        WHERE table_schema = 'main'
        ORDER BY table_name, ordinal_position
    """).fetchall()
    con.close()
    tables = {}
    for table, column, dtype in rows:
        tables.setdefault(table, []).append(f"{column} {dtype}")
    text = ""
    for table, cols in tables.items():
        text += f"CREATE TABLE {table} (\n  " + ",\n  ".join(cols) + "\n);\n\n"
    return text + RELATIONSHIPS

def run_query(sql, max_rows=1000, timeout=30):
    con = connect()

    timer = threading.Timer(timeout, con.interrupt)
    timer.start()

    try:
        cur = con.execute(sql)
        columns = [d[0] for d in cur.description]
        rows = cur.fetchmany(max_rows)

        return pd.DataFrame(rows, columns=columns)

    finally:
        timer.cancel()
        con.close()

def get_value_hints(max_distinct=30):
    """List the real values of short text columns (status, payment type, states)."""
    con = connect()
    cols = con.execute("""SELECT table_name, column_name FROM information_schema.columns
                          WHERE table_schema = 'main' AND data_type = 'VARCHAR'""").fetchall()
    lines = []
    for t, c in cols:
        n = con.execute(f'SELECT COUNT(DISTINCT "{c}") FROM "{t}"').fetchall()[0][0]
        if n <= max_distinct:
            vals = con.execute(f'SELECT DISTINCT "{c}" FROM "{t}" WHERE "{c}" IS NOT NULL ORDER BY 1').fetchall()
            lines.append(f"-- {t}.{c}: " + ", ".join(f"'{v[0]}'" for v in vals))
    con.close()
    return "\n".join(lines)        