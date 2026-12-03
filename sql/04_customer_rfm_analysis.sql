
USE industrial_b2b;

WITH customer_rfm AS (
    SELECT
        o.customer_id,
        DATEDIFF(
            '2026-11-30',
            MAX(o.order_date)
        ) AS R,
        COUNT(DISTINCT o.order_id) AS F,
        SUM(d.line_amount) AS M
    FROM fact_order o
    JOIN fact_order_detail d
        ON o.order_id = d.order_id
    WHERE o.order_status IN ('已完成', '已发货')
    GROUP BY o.customer_id
),

rfm_score AS (
    SELECT
        customer_id,
        R,
        F,
        M,

        NTILE(5) OVER (ORDER BY R DESC) AS R_score,
        NTILE(5) OVER (ORDER BY F ASC) AS F_score,
        NTILE(5) OVER (ORDER BY M ASC) AS M_score

    FROM customer_rfm
)

SELECT
    customer_id AS 客户编号,
    R AS 最近采购间隔天数,
    F AS 采购频次,
    ROUND(M, 2) AS 累计采购金额,
    6 - R_score AS R评分,
    F_score AS F评分,
    M_score AS M评分,

    CASE
        WHEN R_score >= 4 AND F_score >= 4 AND M_score >= 4
            THEN '重要价值客户'
        WHEN R_score >= 4 AND F_score <= 2
            THEN '重要发展客户'
        WHEN R_score <= 2 AND F_score >= 4
            THEN '重要保持客户'
        WHEN R_score <= 2 AND F_score <= 2
            THEN '一般价值客户'
        ELSE '普通客户'
    END AS 客户价值类型

FROM rfm_score
ORDER BY M DESC;
