
import pymysql

connection = pymysql.connect(
    host="localhost",
    port=3306,
    user="root",
    password=input("请输入 MySQL root 密码："),
    database="industrial_b2b",
    charset="utf8mb4"
)

sql_list = [
    """
    CREATE TABLE IF NOT EXISTS dim_salesperson (
        sales_id VARCHAR(20) PRIMARY KEY,
        sales_name VARCHAR(50),
        department VARCHAR(50),
        region VARCHAR(20),
        hire_date DATE,
        manager_id VARCHAR(20),
        FOREIGN KEY (manager_id)
            REFERENCES dim_salesperson(sales_id)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """,

    """
    CREATE TABLE IF NOT EXISTS dim_customer (
        customer_id VARCHAR(20) PRIMARY KEY,
        customer_name VARCHAR(100),
        industry VARCHAR(50),
        region VARCHAR(20),
        city VARCHAR(50),
        customer_level VARCHAR(10),
        register_date DATE,
        sales_id VARCHAR(20),
        credit_limit DECIMAL(15,2),
        customer_status VARCHAR(20),
        FOREIGN KEY (sales_id)
            REFERENCES dim_salesperson(sales_id)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """,

    """
    CREATE TABLE IF NOT EXISTS dim_product (
        product_id VARCHAR(20) PRIMARY KEY,
        product_name VARCHAR(100),
        category VARCHAR(50),
        brand VARCHAR(50),
        unit VARCHAR(20),
        unit_cost DECIMAL(15,2),
        list_price DECIMAL(15,2),
        product_status VARCHAR(20)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """,

    """
    CREATE TABLE IF NOT EXISTS fact_order (
        order_id VARCHAR(20) PRIMARY KEY,
        customer_id VARCHAR(20),
        order_date DATE,
        sales_id VARCHAR(20),
        order_status VARCHAR(20),
        delivery_date DATE,
        payment_terms VARCHAR(30),
        FOREIGN KEY (customer_id)
            REFERENCES dim_customer(customer_id),
        FOREIGN KEY (sales_id)
            REFERENCES dim_salesperson(sales_id)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """,

    """
    CREATE TABLE IF NOT EXISTS fact_order_detail (
        order_detail_id VARCHAR(20) PRIMARY KEY,
        order_id VARCHAR(20),
        product_id VARCHAR(20),
        quantity INT,
        unit_price DECIMAL(15,2),
        discount_rate DECIMAL(8,4),
        unit_cost DECIMAL(15,2),
        line_amount DECIMAL(15,2),
        FOREIGN KEY (order_id)
            REFERENCES fact_order(order_id),
        FOREIGN KEY (product_id)
            REFERENCES dim_product(product_id)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """
]

try:
    with connection.cursor() as cursor:
        for sql in sql_list:
            cursor.execute(sql)

    connection.commit()
    print("五张数据表创建成功！")

    with connection.cursor() as cursor:
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()

        print("\n当前数据库中的数据表：")
        for table in tables:
            print(table[0])

except Exception as e:
    connection.rollback()
    print("创建失败：", e)

finally:
    connection.close()
    print("数据库连接已关闭。")
