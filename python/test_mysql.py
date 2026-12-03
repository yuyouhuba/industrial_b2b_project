
import pymysql
from getpass import getpass

# 连接 MySQL 数据库
try:
    connection = pymysql.connect(
        host="localhost",
        port=3306,
        user="root",
        password=getpass("请输入 MySQL root 密码："),
        database="industrial_b2b",
        charset="utf8mb4"
    )

    print("MySQL 连接成功！")

    with connection.cursor() as cursor:
        cursor.execute("SELECT VERSION();")
        version = cursor.fetchone()
        print("MySQL 版本：", version[0])

        cursor.execute("SELECT DATABASE();")
        database = cursor.fetchone()
        print("当前数据库：", database[0])

    connection.close()
    print("数据库连接已正常关闭。")

except Exception as e:
    print("连接失败：", e)
