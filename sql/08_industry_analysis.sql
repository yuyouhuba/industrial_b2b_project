
SELECT
    c.industry AS 客户行业,
    COUNT(DISTINCT c.customer_id) AS 成交客户数量,
    COUNT(DISTINCT o.order_id) AS 有效订单数量,
    ROUND(SUM(d.line_amount), 2) AS 销售额,

    ROUND(
        SUM(d.line_amount - d.quantity * d.unit_cost), 2
    ) AS 毛利润,

    ROUND(
        SUM(d.line_amount - d.quantity * d.unit_cost)
        / SUM(d.line_amount) * 100, 2
    ) AS 毛利率

FROM dim_customer c
JOIN fact_order o
    ON c.customer_id = o.customer_id
JOIN fact_order_detail d
    ON o.order_id = d.order_id

WHERE o.order_status IN ('已完成', '已发货')

GROUP BY c.industry
ORDER BY 销售额 DESC;
