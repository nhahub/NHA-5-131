import pandas as pd
import duckdb
from pathlib import Path

raw = Path("data/raw")
clean = Path("data/clean")
clean.mkdir(parents=True, exist_ok=True)

def read(name):
    return pd.read_csv(raw / f"olist_{name}_dataset.csv")

customers = read("customers")
sellers = read("sellers")
orders = read("orders")
order_items = read("order_items")
order_payments = read("order_payments")
order_reviews = read("order_reviews")
products = read("products")
translation = pd.read_csv(raw / "product_category_name_translation.csv")

# 1) Dates: text -> real timestamps
for col in ["order_purchase_timestamp", "order_approved_at",
            "order_delivered_carrier_date", "order_delivered_customer_date",
            "order_estimated_delivery_date"]:
    orders[col] = pd.to_datetime(orders[col])
order_items["shipping_limit_date"] = pd.to_datetime(order_items["shipping_limit_date"])
for col in ["review_creation_date", "review_answer_timestamp"]:
    order_reviews[col] = pd.to_datetime(order_reviews[col])

# 2) Reviews: drop the free-text comment columns
order_reviews = order_reviews.drop(columns=["review_comment_title", "review_comment_message"])

# 3) Products: fix typos, add English category, handle missing
products = products.rename(columns={
    "product_name_lenght": "product_name_length",
    "product_description_lenght": "product_description_length",
})
products = products.merge(translation, on="product_category_name", how="left")
products["product_category"] = (
    products["product_category_name_english"]
    .fillna(products["product_category_name"])   # no translation: keep Portuguese name
    .fillna("unknown")                            # no category at all
)
products = products.drop(columns=["product_category_name", "product_category_name_english"])

# 4) Load into DuckDB and export Parquet files (our mini data lake)
tables = {
    "customers": customers, "sellers": sellers, "orders": orders,
    "order_items": order_items, "order_payments": order_payments,
    "order_reviews": order_reviews, "products": products,
}
con = duckdb.connect("data/analytics.duckdb")
for name, df in tables.items():
    con.register("tmp_df", df)
    con.execute(f"CREATE OR REPLACE TABLE {name} AS SELECT * FROM tmp_df")
    con.unregister("tmp_df")
    con.execute(f"COPY {name} TO 'data/clean/{name}.parquet' (FORMAT parquet)")
    n = con.execute(f"SELECT COUNT(*) FROM {name}").fetchall()[0][0]
    print(f"{name}: {n} rows")

# 5) Sanity check: first months of sales (needs a JOIN, so it tests our keys)
print(con.execute("""
    SELECT strftime(o.order_purchase_timestamp, '%Y-%m') AS month,
           ROUND(SUM(i.price), 2) AS sales
    FROM orders o JOIN order_items i ON o.order_id = i.order_id
    GROUP BY month ORDER BY month LIMIT 5
""").fetchall())
con.close()