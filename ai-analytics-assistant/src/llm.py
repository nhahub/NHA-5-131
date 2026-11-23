import re
from functools import lru_cache
import ollama
from db import get_schema_text, get_value_hints, run_query
from validator import validate

PROMPT_V0 = """You are an expert data analyst writing DuckDB SQL.
Rules:
- Return exactly ONE SQL query and nothing else. No explanation.
- Use only the tables and columns in the schema below.
- Write SELECT queries only.

{schema}"""

PROMPT_V1 = """You are an expert data analyst writing DuckDB SQL.
Rules:
- Return exactly ONE SQL query and nothing else. No explanation.
- Write SELECT queries only. Use only the tables and columns in the schema below.
- Use DuckDB functions: date_diff('day', start, end) for day differences, strftime(ts, '%Y-%m') for a year-month label, EXTRACT(year FROM ts) for a year. Do not use DATEDIFF or DATE_FORMAT.
- Revenue or sales means SUM(order_items.price). Do not add freight_value unless the question asks about shipping.
- customers.customer_id is a new id for every order. To count real customers use COUNT(DISTINCT customers.customer_unique_id).
- customer_state and customer_city exist only in customers. seller_state and seller_city exist only in sellers. price exists only in order_items. Dates and order_status exist only in orders. Join tables through the keys listed below, and only use columns from tables you have joined.
- If you need to count or average the results of a GROUP BY, put the GROUP BY in a subquery and aggregate over it.
- Use the exact allowed values listed below.
- Return only the columns the question asks for.

{schema}
-- Allowed values (exact spelling):
{values}"""

# Worked examples for v2. They must NOT be questions from TEST_SET.
EXAMPLES = [
    ("How many items were sold in each month of 2017?",
     "SELECT strftime(o.order_purchase_timestamp, '%Y-%m') AS month, COUNT(*) AS items FROM orders o JOIN order_items i ON o.order_id = i.order_id WHERE EXTRACT(year FROM o.order_purchase_timestamp) = 2017 GROUP BY month ORDER BY month"),

    ("Which 3 product categories have the most items sold?",
     "SELECT p.product_category FROM order_items i JOIN products p ON i.product_id = p.product_id GROUP BY p.product_category ORDER BY COUNT(*) DESC LIMIT 3"),

    ("What is the average number of items per order?",
     "SELECT ROUND(AVG(n), 2) FROM (SELECT order_id, COUNT(*) AS n FROM order_items GROUP BY order_id)"),

    ("How many sellers have sold more than 100 items?",
     "SELECT COUNT(*) FROM (SELECT seller_id FROM order_items GROUP BY seller_id HAVING COUNT(*) > 100)"),

    ("How many unique customers placed an order in 2017?",
     "SELECT COUNT(DISTINCT c.customer_unique_id) FROM customers c JOIN orders o ON c.customer_id = o.customer_id WHERE EXTRACT(year FROM o.order_purchase_timestamp) = 2017"),
]

@lru_cache(maxsize=None)
def build_system_prompt(version):
    schema = get_schema_text()
    if version == "v0":
        return PROMPT_V0.format(schema=schema)
    if version in ("v1", "v2"):
        return PROMPT_V1.format(schema=schema, values=get_value_hints())
    raise ValueError(f"unknown prompt version: {version}")

def extract_sql(text):
    m = re.search(r"```(?:sql)?\s*(.*?)```", text, re.S | re.I)
    sql = m.group(1) if m else text
    return sql.strip().rstrip(";").strip()

def _chat(messages, model):
    resp = ollama.chat(
        model=model,
        messages=messages,
        options={"temperature": 0, "num_ctx": 4096, "num_predict": 400},
        keep_alive="10m",
    )
    return extract_sql(resp["message"]["content"])


def generate_sql(question, model, version="v0", role="admin"):
    """Versions: v0, v1, v2. Add 'r' (v1r, v2r) to enable error-driven retry."""
    retry = version.endswith("r")
    base = version[:-1] if retry else version

    messages = [{"role": "system", "content": build_system_prompt(base)}]
    if base == "v2":
        for q, sql in EXAMPLES:
            messages += [{"role": "user", "content": q},
                         {"role": "assistant", "content": sql}]
    messages.append({"role": "user", "content": question})

    sql = _chat(messages, model)
    if not retry:
        return sql

    for _ in range(2):                       # at most 2 correction attempts
        ok, _reason = validate(sql, role)
        if not ok:
            return sql                       # never execute it here; the pipeline reports it as blocked
        try:
            run_query(sql, max_rows=1)       # does it at least run?
            return sql
        except Exception as e:
            err = str(e).split("\n")[0][:300]
            messages += [
                {"role": "assistant", "content": sql},
                {"role": "user", "content": f"That query failed with this DuckDB error: {err}\n"
                                            "Write a corrected query. Return only the SQL."},
            ]
            sql = _chat(messages, model)
    return sql



def explain_sql(sql, model):
    messages = [
        {"role": "system", "content": "You explain SQL queries to a business user in 2 or 3 short plain-English sentences. "
                                      "Say which data is used, how it is filtered or grouped, and what the result shows. "
                                      "Do not repeat the SQL."},
        {"role": "user", "content": sql},
    ]
    resp = ollama.chat(model=model, messages=messages,
                       options={"temperature": 0, "num_ctx": 2048, "num_predict": 200},
                       keep_alive="10m")
    return resp["message"]["content"].strip()