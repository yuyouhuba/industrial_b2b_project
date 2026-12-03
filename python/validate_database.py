
import pymysql

connection = pymysql.connect(
    host="localhost",
    port=3306,
    user="root",
    password=input("请输入 MySQL root 密码："),
    database="industrial_b2b",
    charset="utf8mb4"
)

# 预期记录数
expected_counts = {
    "dim_salesperson": 30,
    "dim_customer": 1000,
    "dim_product": 100,
    "fact_order": 4579,
    "fact_order_detail": 11417
}

try:
    with connection.cursor() as cursor:

        print("\n========== 一、数据量检查 ==========")

        for table, expected in expected_counts.items():
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            actual = cursor.fetchone()[0]

            status = "通过" if actual == expected else "不通过"

            print(
                f"{table}: 实际 {actual} 条，"
                f"预期 {expected} 条，{status}"
            )

        print("\n========== 二、主键重复检查 ==========")

        primary_keys = {
            "dim_salesperson": "sales_id",
            "dim_customer": "customer_id",
            "dim_product": "product_id",
            "fact_order": "order_id",
            "fact_order_detail": "order_detail_id"
        }

        for table, key in primary_keys.items():
            sql = f"""
            SELECT COUNT(*) FROM (
                SELECT {key}
                FROM {table}
                GROUP BY {key}
                HAVING COUNT(*) > 1
            ) AS duplicates
            """

            cursor.execute(sql)
            duplicates = cursor.fetchone()[0]

            print(f"{table}: 重复主键 {duplicates} 个")

        print("\n========== 三、外键关联检查 ==========")

        checks = {
            "客户关联销售人员": """
                SELECT COUNT(*)
                FROM dim_customer c
                LEFT JOIN dim_salesperson s
                ON c.sales_id = s.sales_id
                WHERE s.sales_id IS NULL
            """,

            "订单关联客户": """
                SELECT COUNT(*)
                FROM fact_order o
                LEFT JOIN dim_customer c
                ON o.customer_id = c.customer_id
                WHERE c.customer_id IS NULL
            """,

            "订单关联销售人员": """
                SELECT COUNT(*)
                FROM fact_order o
                LEFT JOIN dim_salesperson s
                ON o.sales_id = s.sales_id
                WHERE s.sales_id IS NULL
            """,

            "明细关联订单": """
                SELECT COUNT(*)
                FROM fact_order_detail d
                LEFT JOIN fact_order o
                ON d.order_id = o.order_id
                WHERE o.order_id IS NULL
            """,

            "明细关联产品": """
                SELECT COUNT(*)
                FROM fact_order_detail d
                LEFT JOIN dim_product p
                ON d.product_id = p.product_id
                WHERE p.product_id IS NULL
            """
        }

        for name, sql in checks.items():
            cursor.execute(sql)
            errors = cursor.fetchone()[0]
            print(f"{name}: 孤立记录 {errors} 条")

        print("\n========== 四、销售金额检查 ==========")

        cursor.execute("""
            SELECT
                COUNT(*),
                SUM(line_amount)
            FROM fact_order_detail d
            INNER JOIN fact_order o
            ON d.order_id = o.order_id
            WHERE o.order_status IN ('已完成', '已发货')
        """)

        result = cursor.fetchone()

        print("有效订单明细数量：", result[0])
        print("有效销售额：", round(result[1], 2))

finally:
    connection.close()
    print("\n数据库验收程序执行完毕。")
