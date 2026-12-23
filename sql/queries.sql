-- Retail Sales & Customer Analytics: business SQL queries
-- Database: reports/retail_analytics.db  |  Table: sales

-- 1) Headline KPIs
SELECT COUNT(*) AS total_orders,
       COUNT(DISTINCT customer_id) AS unique_customers,
       ROUND(SUM(revenue), 2) AS total_revenue,
       ROUND(SUM(profit), 2) AS total_profit,
       ROUND(100.0 * SUM(profit) / SUM(revenue), 2) AS profit_margin_pct,
       ROUND(AVG(revenue), 2) AS average_order_value,
       ROUND(100.0 * AVG(returned), 2) AS return_rate_pct
FROM sales;

-- 2) Monthly revenue trend with month-over-month growth
WITH monthly AS (
    SELECT strftime('%Y-%m', order_date) AS month,
           COUNT(*) AS orders,
           SUM(revenue) AS revenue
    FROM sales
    GROUP BY month
)
SELECT month, orders, ROUND(revenue, 2) AS revenue,
       ROUND(100.0 * (revenue - LAG(revenue) OVER (ORDER BY month))
             / LAG(revenue) OVER (ORDER BY month), 2) AS growth_pct
FROM monthly
ORDER BY month;

-- 3) Category performance: revenue, margin, rating, returns
SELECT category,
       COUNT(*) AS orders,
       ROUND(SUM(revenue), 2) AS revenue,
       ROUND(SUM(profit), 2) AS profit,
       ROUND(100.0 * SUM(profit) / SUM(revenue), 2) AS margin_pct,
       ROUND(AVG(rating), 2) AS avg_rating,
       ROUND(100.0 * AVG(returned), 2) AS return_rate_pct
FROM sales
GROUP BY category
ORDER BY revenue DESC;

-- 4) Top 10 cities by revenue
SELECT city, region, COUNT(*) AS orders,
       ROUND(SUM(revenue), 2) AS revenue,
       ROUND(SUM(profit), 2) AS profit
FROM sales
GROUP BY city, region
ORDER BY revenue DESC
LIMIT 10;

-- 5) Discount impact on profit margin
SELECT discount_pct,
       COUNT(*) AS orders,
       ROUND(SUM(revenue), 2) AS revenue,
       ROUND(100.0 * SUM(profit) / SUM(revenue), 2) AS margin_pct,
       ROUND(AVG(revenue), 2) AS avg_order_value
FROM sales
GROUP BY discount_pct
ORDER BY discount_pct;

-- 6) Online vs Store comparison
SELECT channel, COUNT(*) AS orders,
       ROUND(SUM(revenue), 2) AS revenue,
       ROUND(AVG(revenue), 2) AS avg_order_value,
       ROUND(100.0 * AVG(returned), 2) AS return_rate_pct
FROM sales
GROUP BY channel;

-- 7) Top 10 customers by lifetime value
SELECT customer_id, customer_segment,
       COUNT(*) AS orders,
       ROUND(SUM(revenue), 2) AS lifetime_value,
       MAX(order_date) AS last_order_date
FROM sales
GROUP BY customer_id, customer_segment
ORDER BY lifetime_value DESC
LIMIT 10;

-- 8) Loss-making orders by category (discount/cost control check)
SELECT category, COUNT(*) AS loss_orders,
       ROUND(SUM(profit), 2) AS total_loss
FROM sales
WHERE profit < 0
GROUP BY category
ORDER BY total_loss ASC;
