# (difficulty, question, correct SQL)
TEST_SET = [
    # ---------- EASY ----------
    ("easy", "How many orders are there?",
     "SELECT COUNT(*) FROM orders"),
    ("easy", "How many unique customers are there?",
     "SELECT COUNT(DISTINCT customer_unique_id) FROM customers"),
    ("easy", "How many sellers are there?",
     "SELECT COUNT(*) FROM sellers"),
    ("easy", "How many orders were canceled?",
     "SELECT COUNT(*) FROM orders WHERE order_status = 'canceled'"),
    ("easy", "What is the total revenue from items sold?",
     "SELECT ROUND(SUM(price), 2) FROM order_items"),
    ("easy", "What is the average review score?",
     "SELECT ROUND(AVG(review_score), 2) FROM order_reviews"),
    ("easy", "How many products are in the toys category?",
     "SELECT COUNT(*) FROM products WHERE product_category = 'toys'"),
    ("easy", "What is the highest item price?",
     "SELECT MAX(price) FROM order_items"),
    ("easy", "How many unique customers are from the state SP?",
     "SELECT COUNT(DISTINCT customer_unique_id) FROM customers WHERE customer_state = 'SP'"),
    ("easy", "What are the different payment types?",
     "SELECT DISTINCT payment_type FROM order_payments ORDER BY payment_type"),

    # ---------- MEDIUM ----------
    ("medium", "What are the top 5 product categories by revenue?",
     """SELECT p.product_category, ROUND(SUM(i.price), 2) AS revenue
        FROM order_items i JOIN products p ON i.product_id = p.product_id
        GROUP BY p.product_category ORDER BY revenue DESC LIMIT 5"""),
    ("medium", "How many orders are there for each order status?",
     "SELECT order_status, COUNT(*) AS n FROM orders GROUP BY order_status ORDER BY n DESC"),
    ("medium", "What was the total revenue for each month of 2017?",
     """SELECT strftime(o.order_purchase_timestamp, '%Y-%m') AS month, ROUND(SUM(i.price), 2) AS revenue
        FROM orders o JOIN order_items i ON o.order_id = i.order_id
        WHERE EXTRACT(year FROM o.order_purchase_timestamp) = 2017
        GROUP BY month ORDER BY month"""),
    ("medium", "What is the average freight value for each customer state?",
     """SELECT c.customer_state, ROUND(AVG(i.freight_value), 2) AS avg_freight
        FROM order_items i JOIN orders o ON i.order_id = o.order_id
        JOIN customers c ON o.customer_id = c.customer_id
        GROUP BY c.customer_state ORDER BY c.customer_state"""),
    ("medium", "Which payment type is used the most?",
     """SELECT payment_type FROM order_payments
        GROUP BY payment_type ORDER BY COUNT(*) DESC LIMIT 1"""),
    ("medium", "Who are the top 10 sellers by revenue?",
     """SELECT seller_id, ROUND(SUM(price), 2) AS revenue FROM order_items
        GROUP BY seller_id ORDER BY revenue DESC LIMIT 10"""),
    ("medium", "How many orders have an actual delivery date later than the estimated delivery date?",
     """SELECT COUNT(*) FROM orders
        WHERE order_delivered_customer_date > order_estimated_delivery_date"""),
    ("medium", "How many orders did each customer state place?",
     """SELECT c.customer_state, COUNT(*) AS n_orders
        FROM orders o JOIN customers c ON o.customer_id = c.customer_id
        GROUP BY c.customer_state ORDER BY c.customer_state"""),
    ("medium", "How many sellers are there in each state?",
     "SELECT seller_state, COUNT(*) AS n FROM sellers GROUP BY seller_state ORDER BY seller_state"),
    ("medium", "What is the average number of installments for credit card payments?",
     """SELECT ROUND(AVG(payment_installments), 2) FROM order_payments
        WHERE payment_type = 'credit_card'"""),
    ("medium", "Which 5 cities have the most unique customers?",
     """SELECT customer_city FROM customers
        GROUP BY customer_city ORDER BY COUNT(DISTINCT customer_unique_id) DESC LIMIT 5"""),
    ("medium", "What is the total revenue of delivered orders only?",
     """SELECT ROUND(SUM(i.price), 2) FROM order_items i
        JOIN orders o ON i.order_id = o.order_id WHERE o.order_status = 'delivered'"""),

    # ---------- HARD ----------
    ("hard", "For each month of 2018, show the number of orders and the total revenue.",
     """SELECT strftime(o.order_purchase_timestamp, '%Y-%m') AS month,
               COUNT(DISTINCT o.order_id) AS n_orders, ROUND(SUM(i.price), 2) AS revenue
        FROM orders o JOIN order_items i ON o.order_id = i.order_id
        WHERE EXTRACT(year FROM o.order_purchase_timestamp) = 2018
        GROUP BY month ORDER BY month"""),
    ("hard", "How many unique customers placed more than one order?",
     """SELECT COUNT(*) FROM (
          SELECT c.customer_unique_id FROM customers c JOIN orders o ON c.customer_id = o.customer_id
          GROUP BY c.customer_unique_id HAVING COUNT(DISTINCT o.order_id) > 1)"""),
    ("hard", "What are the top 3 product categories by revenue for customers in the state SP?",
     """SELECT p.product_category, ROUND(SUM(i.price), 2) AS revenue
        FROM order_items i JOIN orders o ON i.order_id = o.order_id
        JOIN customers c ON o.customer_id = c.customer_id
        JOIN products p ON i.product_id = p.product_id
        WHERE c.customer_state = 'SP'
        GROUP BY p.product_category ORDER BY revenue DESC LIMIT 3"""),
    ("hard", "What is the average delivery time in days, from purchase to delivery, for delivered orders?",
     """SELECT ROUND(AVG(date_diff('day', order_purchase_timestamp, order_delivered_customer_date)), 2)
        FROM orders WHERE order_status = 'delivered' AND order_delivered_customer_date IS NOT NULL"""),
    ("hard", "Which product categories have an average item price above 200 and at least 100 items sold?",
     """SELECT p.product_category
        FROM order_items i JOIN products p ON i.product_id = p.product_id
        GROUP BY p.product_category HAVING AVG(i.price) > 200 AND COUNT(*) >= 100"""),
    ("hard", "What percentage of orders were canceled?",
     """SELECT ROUND(100.0 * SUM(CASE WHEN order_status = 'canceled' THEN 1 ELSE 0 END) / COUNT(*), 2)
        FROM orders"""),
    ("hard", "What is the average order value, where an order's value is the sum of its item prices?",
     """SELECT ROUND(AVG(order_total), 2) FROM (
          SELECT order_id, SUM(price) AS order_total FROM order_items GROUP BY order_id)"""),
    ("hard", "Which month had the highest revenue overall?",
     """SELECT strftime(o.order_purchase_timestamp, '%Y-%m') AS month, ROUND(SUM(i.price), 2) AS revenue
        FROM orders o JOIN order_items i ON o.order_id = i.order_id
        GROUP BY month ORDER BY revenue DESC LIMIT 1"""),
    ("hard", "How many orders were paid using more than one payment type?",
     """SELECT COUNT(*) FROM (
          SELECT order_id FROM order_payments GROUP BY order_id HAVING COUNT(DISTINCT payment_type) > 1)"""),
]