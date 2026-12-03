
# =====================================================
# 工业品 B2B 项目：第一轮数据质量检查
# =====================================================

from pathlib import Path
import pandas as pd

# 1. 定位项目文件夹
BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data" / "raw"

# 2. 读取五张 CSV 数据表
customer = pd.read_csv(DATA_DIR / "dim_customer.csv")
product = pd.read_csv(DATA_DIR / "dim_product.csv")
salesperson = pd.read_csv(DATA_DIR / "dim_salesperson.csv")
orders = pd.read_csv(DATA_DIR / "fact_order.csv")
order_detail = pd.read_csv(DATA_DIR / "fact_order_detail.csv")

# 3. 将五张表放入字典，方便统一检查
tables = {
    "客户表": customer,
    "产品表": product,
    "销售人员表": salesperson,
    "订单表": orders,
    "订单明细表": order_detail
}

print("=" * 50)
print("第一部分：数据规模检查")
print("=" * 50)

for name, df in tables.items():

    print(f"\n{name}")

    print("数据行数：", df.shape[0])
    print("数据列数：", df.shape[1])

    print("字段名称：", list(df.columns))


# 4. 检查每张表的缺失值
print("\n" + "=" * 50)
print("第二部分：缺失值检查")
print("=" * 50)

for name, df in tables.items():

    print(f"\n{name} 缺失值：")

    print(df.isnull().sum())


# 5. 检查主键是否重复
print("\n" + "=" * 50)
print("第三部分：主键重复检查")
print("=" * 50)

primary_keys = {
    "客户表": (customer, "customer_id"),
    "产品表": (product, "product_id"),
    "销售人员表": (salesperson, "sales_id"),
    "订单表": (orders, "order_id"),
    "订单明细表": (order_detail, "order_detail_id")
}

for name, (df, key) in primary_keys.items():

    duplicate_count = df[key].duplicated().sum()

    print(f"{name} 重复主键数量：{duplicate_count}")


# 6. 检查外键是否匹配
print("\n" + "=" * 50)
print("第四部分：外键关联检查")
print("=" * 50)

print(
    "订单表中找不到对应客户的记录：",
    (~orders["customer_id"].isin(customer["customer_id"])).sum()
)

print(
    "订单表中找不到对应销售人员的记录：",
    (~orders["sales_id"].isin(salesperson["sales_id"])).sum()
)

print(
    "订单明细表中找不到对应订单的记录：",
    (~order_detail["order_id"].isin(orders["order_id"])).sum()
)

print(
    "订单明细表中找不到对应产品的记录：",
    (~order_detail["product_id"].isin(product["product_id"])).sum()
)


# 7. 检查客户复购情况
print("\n" + "=" * 50)
print("第五部分：客户复购检查")
print("=" * 50)

valid_orders = orders[
    orders["order_status"].isin(["已完成", "已发货"])
]

customer_order_counts = (
    valid_orders.groupby("customer_id")["order_id"]
    .nunique()
)

repeat_customers = (
    customer_order_counts[customer_order_counts >= 2]
)

print("有有效订单的客户数量：", len(customer_order_counts))
print("发生复购的客户数量：", len(repeat_customers))

print(
    "复购客户占成交客户比例：",
    round(
        len(repeat_customers) / len(customer_order_counts) * 100,
        2
    ),
    "%"
)


# 8. 检查客户状态分布
print("\n" + "=" * 50)
print("第六部分：客户状态检查")
print("=" * 50)

print(customer["customer_status"].value_counts())


# 9. 检查订单状态分布
print("\n" + "=" * 50)
print("第七部分：订单状态检查")
print("=" * 50)

print(orders["order_status"].value_counts())


print("\n数据质量检查程序运行完毕！")
