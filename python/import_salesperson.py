
import pandas as pd
import pymysql

# 读取销售人员 CSV 文件
df = pd.read_csv("data/raw/dim_salesperson.csv")

# 将缺失的 manager_id 转换为 None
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
    INSERT INTO dim_salesperson
    (sales_id, sales_name, department, region, hire_date, manager_id)
    VALUES (%s, %s, %s, %s, %s, %s)
    """

    data = list(df.itertuples(index=False, name=None))

    with connection.cursor() as cursor:
        cursor.executemany(sql, data)

    connection.commit()

    print("销售人员数据导入成功！")
    print("导入行数：", len(data))

    with connection.cursor() as cursor:
        cursor.execute("SELECT COUNT(*) FROM dim_salesperson")
        print("数据库实际行数：", cursor.fetchone()[0])

except Exception as e:
    connection.rollback()
    print("导入失败：", e)

finally:
    connection.close()
    print("数据库连接已关闭。")
