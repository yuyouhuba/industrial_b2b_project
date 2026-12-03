
USE industrial_b2b;

SELECT
    customer_status AS 客户状态,
    COUNT(*) AS 客户数量,
    ROUND(
        COUNT(*) * 100.0 /
        (SELECT COUNT(*) FROM dim_customer), 2
    ) AS 客户占比百分比

FROM dim_customer
GROUP BY customer_status
ORDER BY 客户数量 DESC;

SELECT
    c.customer_status AS 客户状态,
    COUNT(DISTINCT c.customer_id) AS 客户数量,
    ROUND(SUM(d.line_amount), 2) AS 销售额,
    ROUND(
        SUM(d.line_amount - d.quantity * d.unit_cost), 2
    ) AS 毛利润

FROM dim_customer c
JOIN fact_order o
    ON c.customer_id = o.customer_id
JOIN fact_order_detail d
    ON o.order_id = d.order_id

WHERE o.order_status IN ('已完成', '已发货')

GROUP BY c.customer_status
ORDER BY 销售额 DESC;
