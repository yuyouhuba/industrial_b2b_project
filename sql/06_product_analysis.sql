
SELECT
    p.category AS 产品类别,
    COUNT(DISTINCT p.product_id) AS 产品数量,
    SUM(d.quantity) AS 销售数量,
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
    ) AS 毛利率

FROM fact_order_detail d
JOIN dim_product p
    ON d.product_id = p.product_id
JOIN fact_order o
    ON d.order_id = o.order_id

WHERE o.order_status IN ('已完成', '已发货')

GROUP BY p.category
ORDER BY 销售额 DESC;
