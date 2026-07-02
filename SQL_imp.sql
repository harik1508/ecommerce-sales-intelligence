Use ecommerce_db;

-- Q1: How many total orders do we have?
SELECT COUNT(*) AS total_orders FROM orders;

-- Q2: What are the different order statuses?
SELECT order_status, COUNT(*) AS count
FROM orders
GROUP BY order_status
ORDER BY count DESC;

-- Q3: Total revenue generated
SELECT ROUND(SUM(payment_value), 2) AS total_revenue
FROM order_payments;

-- Q4: Top 10 cities by number of customers
SELECT customer_city, COUNT(*) AS num_customers
FROM customers
GROUP BY customer_city
ORDER BY num_customers DESC
LIMIT 10;

-- Q5: Revenue by product category (JOIN 4 tables)
SELECT 
    ct.product_category_name_english AS category,
    COUNT(DISTINCT oi.order_id) AS total_orders,
    ROUND(SUM(oi.price), 2) AS total_revenue
FROM order_items oi
JOIN products p ON oi.product_id = p.product_id
JOIN category_translation ct ON p.product_category_name = ct.product_category_name
GROUP BY ct.product_category_name_english
ORDER BY total_revenue DESC
LIMIT 15;

-- Q6: Average review score per product category
SELECT 
    ct.product_category_name_english AS category,
    ROUND(AVG(r.review_score), 2) AS avg_review_score,
    COUNT(r.review_id) AS total_reviews
FROM order_reviews r
JOIN order_items oi ON r.order_id = oi.order_id
JOIN products p ON oi.product_id = p.product_id
JOIN category_translation ct ON p.product_category_name = ct.product_category_name
GROUP BY ct.product_category_name_english
ORDER BY avg_review_score DESC;

-- Q7: Monthly revenue trend
SELECT 
    DATE_FORMAT(o.order_purchase_timestamp, '%Y-%m') AS month,
    ROUND(SUM(op.payment_value), 2) AS monthly_revenue,
    COUNT(DISTINCT o.order_id) AS total_orders
FROM orders o
JOIN order_payments op ON o.order_id = op.order_id
WHERE o.order_status = 'delivered'
GROUP BY month
ORDER BY month;

-- Q8: Average order value (AOV)
SELECT 
    ROUND(SUM(payment_value) / COUNT(DISTINCT order_id), 2) AS avg_order_value
FROM order_payments;

-- Q9: CTE — Monthly revenue with running total
-- A CTE is like a temporary named result you can reuse
WITH monthly_revenue AS (
    SELECT 
        DATE_FORMAT(o.order_purchase_timestamp, '%Y-%m') AS month,
        ROUND(SUM(op.payment_value), 2) AS revenue
    FROM orders o
    JOIN order_payments op ON o.order_id = op.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY month
)
SELECT 
    month,
    revenue,
    ROUND(SUM(revenue) OVER (ORDER BY month), 2) AS running_total
FROM monthly_revenue
ORDER BY month;

-- Q10: Window function — Rank sellers by revenue
SELECT 
    seller_id,
    ROUND(SUM(price), 2) AS total_revenue,
    RANK() OVER (ORDER BY SUM(price) DESC) AS revenue_rank
FROM order_items
GROUP BY seller_id
ORDER BY revenue_rank
LIMIT 20;

-- Q11: Delivery time analysis
SELECT 
    ROUND(AVG(DATEDIFF(order_delivered_customer_date, order_purchase_timestamp)), 1) AS avg_delivery_days,
    MIN(DATEDIFF(order_delivered_customer_date, order_purchase_timestamp)) AS fastest_delivery,
    MAX(DATEDIFF(order_delivered_customer_date, order_purchase_timestamp)) AS slowest_delivery
FROM orders
WHERE order_status = 'delivered'
AND order_delivered_customer_date IS NOT NULL;

-- Q12: Late delivery rate (estimated vs actual)
SELECT 
    COUNT(*) AS total_delivered,
    SUM(CASE WHEN order_delivered_customer_date > order_estimated_delivery_date THEN 1 ELSE 0 END) AS late_orders,
    ROUND(
        100.0 * SUM(CASE WHEN order_delivered_customer_date > order_estimated_delivery_date THEN 1 ELSE 0 END) / COUNT(*),
        2
    ) AS late_delivery_pct
FROM orders
WHERE order_status = 'delivered'
AND order_delivered_customer_date IS NOT NULL;

-- Q13: Payment method breakdown
SELECT 
    payment_type,
    COUNT(*) AS num_transactions,
    ROUND(SUM(payment_value), 2) AS total_value,
    ROUND(AVG(payment_value), 2) AS avg_value
FROM order_payments
GROUP BY payment_type
ORDER BY total_value DESC;

-- Q14: Repeat customers vs one-time buyers
SELECT 
    order_count,
    COUNT(*) AS num_customers,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER(), 2) AS pct
FROM (
    SELECT customer_unique_id, COUNT(o.order_id) AS order_count
    FROM customers c
    JOIN orders o ON c.customer_id = o.customer_id
    GROUP BY customer_unique_id
) AS customer_orders
GROUP BY order_count
ORDER BY order_count;

-- Q15: Top 10 best selling products
SELECT 
    p.product_id,
    ct.product_category_name_english AS category,
    COUNT(oi.order_id) AS times_ordered,
    ROUND(SUM(oi.price), 2) AS total_revenue
FROM order_items oi
JOIN products p ON oi.product_id = p.product_id
LEFT JOIN category_translation ct ON p.product_category_name = ct.product_category_name
GROUP BY p.product_id, category
ORDER BY times_ordered DESC
LIMIT 10;

-- Q16: Revenue and orders by state
SELECT 
    c.customer_state,
    COUNT(DISTINCT o.order_id) AS total_orders,
    ROUND(SUM(op.payment_value), 2) AS total_revenue
FROM customers c
JOIN orders o ON c.customer_id = o.customer_id
JOIN order_payments op ON o.order_id = op.order_id
GROUP BY c.customer_state
ORDER BY total_revenue DESC;

-- Q17: CTE — Find customers who haven't ordered in 6+ months (churn risk)
WITH last_order AS (
    SELECT 
        c.customer_unique_id,
        MAX(o.order_purchase_timestamp) AS last_order_date
    FROM customers c
    JOIN orders o ON c.customer_id = o.customer_id
    GROUP BY c.customer_unique_id
)
SELECT 
    customer_unique_id,
    last_order_date,
    DATEDIFF('2018-10-01', last_order_date) AS days_since_last_order
FROM last_order
WHERE DATEDIFF('2018-10-01', last_order_date) >= 180
ORDER BY days_since_last_order DESC
LIMIT 20;

-- Q18: Window function — Month over month revenue growth %
WITH monthly AS (
    SELECT 
        DATE_FORMAT(o.order_purchase_timestamp, '%Y-%m') AS month,
        ROUND(SUM(op.payment_value), 2) AS revenue
    FROM orders o
    JOIN order_payments op ON o.order_id = op.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY month
)
SELECT 
    month,
    revenue,
    LAG(revenue) OVER (ORDER BY month) AS prev_month_revenue,
    ROUND(
        100.0 * (revenue - LAG(revenue) OVER (ORDER BY month)) / LAG(revenue) OVER (ORDER BY month),
        2
    ) AS growth_pct
FROM monthly
ORDER BY month;

-- Q19: Freight cost as % of order value by state
SELECT 
    c.customer_state,
    ROUND(AVG(oi.price), 2) AS avg_item_price,
    ROUND(AVG(oi.freight_value), 2) AS avg_freight,
    ROUND(100.0 * AVG(oi.freight_value) / AVG(oi.price), 2) AS freight_pct
FROM order_items oi
JOIN orders o ON oi.order_id = o.order_id
JOIN customers c ON o.customer_id = c.customer_id
GROUP BY c.customer_state
ORDER BY freight_pct DESC;

-- Q20: Review score distribution with running % 
SELECT 
    review_score,
    COUNT(*) AS count,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER(), 2) AS pct,
    ROUND(SUM(COUNT(*)) OVER (ORDER BY review_score) * 100.0 / SUM(COUNT(*)) OVER(), 2) AS cumulative_pct
FROM order_reviews
GROUP BY review_score
ORDER BY review_score;