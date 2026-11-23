# Hold-out questions: never used to tune any prompt. (difficulty, question, correct SQL)
HOLDOUT_SET = [
    # ---------- EASY ----------
    ("easy", "How many products are there?",
     "SELECT COUNT(*) FROM products"),
    ("easy", "How many reviews have a score of 5?",
     "SELECT COUNT(*) FROM order_reviews WHERE review_score = 5"),
    ("easy", "What is the average price of all items sold?",
     "SELECT ROUND(AVG(price), 2) FROM order_items"),
    ("easy", "How many orders were placed in 2017?",
     "SELECT COUNT(*) FROM orders WHERE EXTRACT(year FROM order_purchase_timestamp) = 2017"),
    ("easy", "How many unique customers are from the state RJ?",
     "SELECT COUNT(DISTINCT customer_unique_id) FROM customers WHERE customer_state = 'RJ'"),

    # ---------- MEDIUM ----------
    ("medium", "How many reviews are there for each review score?",
     "SELECT review_score, COUNT(*) AS n FROM order_reviews GROUP BY review_score ORDER BY review_score"),
    ("medium", "What is the total payment value for each payment type?",
     """SELECT payment_type, ROUND(SUM(payment_value), 2) AS total
        FROM order_payments GROUP BY payment_type ORDER BY payment_type"""),
    ("medium", "Which 5 sellers have sold the most items?",
     "SELECT seller_id FROM order_items GROUP BY seller_id ORDER BY COUNT(*) DESC LIMIT 5"),
    ("medium", "What is the average review score for each product category?",
     """SELECT p.product_category, ROUND(AVG(r.review_score), 2) AS avg_score
        FROM order_reviews r JOIN order_items i ON r.order_id = i.order_id
        JOIN products p ON i.product_id = p.product_id
        GROUP BY p.product_category ORDER BY p.product_category"""),
    ("medium", "How many delivered orders are there for each purchase year?",
     """SELECT EXTRACT(year FROM order_purchase_timestamp) AS yr, COUNT(*) AS n
        FROM orders WHERE order_status = 'delivered' GROUP BY yr ORDER BY yr"""),
    ("medium", "What is the total freight value for orders from customers in the state MG?",
     """SELECT ROUND(SUM(i.freight_value), 2)
        FROM order_items i JOIN orders o ON i.order_id = o.order_id
        JOIN customers c ON o.customer_id = c.customer_id
        WHERE c.customer_state = 'MG'"""),
    ("medium", "Which month of 2017 had the most orders?",
     """SELECT strftime(order_purchase_timestamp, '%Y-%m') AS month FROM orders
        WHERE EXTRACT(year FROM order_purchase_timestamp) = 2017
        GROUP BY month ORDER BY COUNT(*) DESC LIMIT 1"""),

    # ---------- HARD ----------
    ("hard", "What is the average total payment value per order?",
     """SELECT ROUND(AVG(total), 2) FROM (
          SELECT order_id, SUM(payment_value) AS total FROM order_payments GROUP BY order_id)"""),
    ("hard", "How many sellers have an average review score below 3?",
     """SELECT COUNT(*) FROM (
          SELECT i.seller_id FROM order_items i JOIN order_reviews r ON i.order_id = r.order_id
          GROUP BY i.seller_id HAVING AVG(r.review_score) < 3)"""),
    ("hard", "Which 3 customer states have the highest average order value?",
     """SELECT customer_state FROM (
          SELECT c.customer_state, AVG(x.total) AS avg_total
          FROM (SELECT o.order_id, o.customer_id, SUM(i.price) AS total
                FROM orders o JOIN order_items i ON o.order_id = i.order_id
                GROUP BY o.order_id, o.customer_id) x
          JOIN customers c ON x.customer_id = c.customer_id
          GROUP BY c.customer_state)
        ORDER BY avg_total DESC LIMIT 3"""),
    ("hard", "How many orders contain more than 3 items?",
     """SELECT COUNT(*) FROM (
          SELECT order_id FROM order_items GROUP BY order_id HAVING COUNT(*) > 3)"""),
]