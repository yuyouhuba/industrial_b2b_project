
USE industrial_b2b;

SELECT
    DATE_FORMAT(o.order_date, '%Y-%m') AS 月份,

    COUNT(DISTINCT o.order_id) AS 有效订单数量,

    ROUND(SUM(d.line_amount), 2) AS 销售额,

    ROUND(
        SUM(d.quantity * d.unit_cost), 2
    ) AS 销售成本,

    ROUND(
        SUM(d.line_amount - d.quantity * d.unit_cost), 2
    ) AS 毛利润,

    ROUND(
        SUM(d.line_amount - d.quantity * d.unit_cost)
        / SUM(d.line_amount) * 100, 2
    ) AS 毛利率百分比

FROM fact_order o

JOIN fact_order_detail d
    ON o.order_id = d.order_id

WHERE o.order_status IN ('已完成', '已发货')

GROUP BY DATE_FORMAT(o.order_date, '%Y-%m')

ORDER BY 月份;
