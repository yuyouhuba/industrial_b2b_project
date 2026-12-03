
import pandas as pd
import pymysql

# 读取产品数据
df = pd.read_csv("data/raw/dim_product.csv")

# 将缺失值转换为 None
df = df.astype(object).where(pd.notna(df), None)

# 连接 MySQL
connection = pymysql.connect(
    host="localhost",
    port=3306,
    user="root",
    password=input("请输入 MySQL root 密码："),
    database="industrial_b2b",
    charset="utf8mb4"
)

try:
    sql = """
    INSERT INTO dim_product (
        product_id,
        product_name,
        category,
        brand,
        unit,
        unit_cost,
        list_price,
        product_status
    )
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """

    data = list(df.itertuples(index=False, name=None))

    with connection.cursor() as cursor:
        cursor.executemany(sql, data)

    connection.commit()

    print("产品数据导入成功！")
    print("导入行数：", len(data))

    with connection.cursor() as cursor:
        cursor.execute("SELECT COUNT(*) FROM dim_product")
        print("数据库实际行数：", cursor.fetchone()[0])

except Exception as e:
    connection.rollback()
    print("导入失败：", e)

finally:
    connection.close()
    print("数据库连接已关闭。")
