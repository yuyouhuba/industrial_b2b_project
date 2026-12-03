
SELECT
    s.sales_id AS 销售人员编号,
    s.sales_name AS 销售人员,
    s.region AS 所属区域,

    COUNT(DISTINCT o.order_id) AS 有效订单数量,
    COUNT(DISTINCT o.customer_id) AS 成交客户数量,

    ROUND(SUM(d.line_amount), 2) AS 销售额,

    ROUND(
        SUM(d.line_amount - d.quantity * d.unit_cost), 2
    ) AS 毛利润,

    ROUND(
        SUM(d.line_amount - d.quantity * d.unit_cost)
        / SUM(d.line_amount) * 100, 2
    ) AS 毛利率

FROM dim_salesperson s
JOIN fact_order o
    ON s.sales_id = o.sales_id
JOIN fact_order_detail d
    ON o.order_id = d.order_id

WHERE o.order_status IN ('已完成', '已发货')

GROUP BY s.sales_id, s.sales_name, s.region
ORDER BY 销售额 DESC;
