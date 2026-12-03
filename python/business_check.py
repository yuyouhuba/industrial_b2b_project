
# =====================================================
# 工业品 B2B 项目：第二轮业务合理性检查
# =====================================================

from pathlib import Path
import pandas as pd

# 1. 读取数据
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "raw"

customer = pd.read_csv(DATA_DIR / "dim_customer.csv")
product = pd.read_csv(DATA_DIR / "dim_product.csv")
orders = pd.read_csv(DATA_DIR / "fact_order.csv")
detail = pd.read_csv(DATA_DIR / "fact_order_detail.csv")

# 2. 只分析有效订单
valid_orders = orders[
    orders["order_status"].isin(["已完成", "已发货"])
].copy()

# 3. 将订单和订单明细关联
analysis = detail.merge(
    valid_orders[["order_id", "customer_id"]],
    on="order_id",
    how="inner"
)

# 4. 关联客户信息
analysis = analysis.merge(
    customer[
        ["customer_id", "region", "customer_level", "industry"]
    ],
    on="customer_id",
    how="left"
)

# 5. 关联产品信息
analysis = analysis.merge(
    product[["product_id", "category"]],
    on="product_id",
    how="left"
)

# 6. 计算销售额、成本和毛利润
analysis["sales_amount"] = analysis["line_amount"]

analysis["cost_amount"] = (
    analysis["quantity"] * analysis["unit_cost"]
)

analysis["gross_profit"] = (
    analysis["sales_amount"] - analysis["cost_amount"]
)

print("=" * 50)
print("第一部分：整体经营情况")
print("=" * 50)

total_sales = analysis["sales_amount"].sum()
total_cost = analysis["cost_amount"].sum()
total_profit = analysis["gross_profit"].sum()

gross_margin = total_profit / total_sales

print("有效订单数量：", valid_orders["order_id"].nunique())
print("有效订单明细数量：", len(analysis))
print("销售额：", round(total_sales, 2))
print("销售成本：", round(total_cost, 2))
print("毛利润：", round(total_profit, 2))
print("毛利率：", round(gross_margin * 100, 2), "%")


# =====================================================
# 7. 地区销售额分析
# =====================================================

print("\n" + "=" * 50)
print("第二部分：不同地区销售情况")
print("=" * 50)

region_result = (
    analysis.groupby("region")
    .agg(
        sales_amount=("sales_amount", "sum"),
        gross_profit=("gross_profit", "sum"),
        order_count=("order_id", "nunique")
    )
    .reset_index()
)

region_result["gross_margin"] = (
    region_result["gross_profit"]
    / region_result["sales_amount"]
)

region_result = region_result.sort_values(
    "sales_amount", ascending=False
)

print(region_result.round(2).to_string(index=False))


# =====================================================
# 8. 客户等级分析
# =====================================================

print("\n" + "=" * 50)
print("第三部分：不同客户等级销售情况")
print("=" * 50)

level_result = (
    analysis.groupby("customer_level")
    .agg(
        sales_amount=("sales_amount", "sum"),
        gross_profit=("gross_profit", "sum"),
        customer_count=("customer_id", "nunique")
    )
    .reset_index()
)

level_result["avg_sales_per_customer"] = (
    level_result["sales_amount"]
    / level_result["customer_count"]
)

print(level_result.round(2).to_string(index=False))


# =====================================================
# 9. 产品类别利润分析
# =====================================================

print("\n" + "=" * 50)
print("第四部分：不同产品类别利润情况")
print("=" * 50)

category_result = (
    analysis.groupby("category")
    .agg(
        sales_amount=("sales_amount", "sum"),
        cost_amount=("cost_amount", "sum"),
        gross_profit=("gross_profit", "sum")
    )
    .reset_index()
)

category_result["gross_margin"] = (
    category_result["gross_profit"]
    / category_result["sales_amount"]
)

category_result = category_result.sort_values(
    "gross_margin", ascending=False
)

print(category_result.round(4).to_string(index=False))


# =====================================================
# 10. 客户行业销售情况
# =====================================================

print("\n" + "=" * 50)
print("第五部分：不同客户行业销售情况")
print("=" * 50)

industry_result = (
    analysis.groupby("industry")
    .agg(
        sales_amount=("sales_amount", "sum"),
        customer_count=("customer_id", "nunique")
    )
    .reset_index()
    .sort_values("sales_amount", ascending=False)
)

print(industry_result.round(2).to_string(index=False))


print("\n第二轮业务合理性检查完成！")
