
# ============================================================
# 工业品 B2B 客户生命周期与销售经营分析平台
# 模块：模拟数据生成
# 功能：生成客户、产品、销售人员、订单、订单明细五张数据表
# ============================================================

from pathlib import Path
from datetime import date, timedelta

import numpy as np
import pandas as pd


# ============================================================
# 1. 基础参数
# ============================================================

SEED = 42
rng = np.random.default_rng(SEED)

START_DATE = date(2024, 1, 1)
END_DATE = date(2026, 11, 30)

CUSTOMER_COUNT = 1000
BUYER_COUNT = 850
PRODUCT_COUNT = 100

# 自动定位项目根目录
BASE_DIR = Path(__file__).resolve().parent.parent

# 数据输出文件夹
OUTPUT_DIR = BASE_DIR / "data" / "raw"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# ============================================================
# 2. 地区和行业设置
# ============================================================

regions = [
    "华东", "华南", "华北",
    "华中", "西南", "西北"
]

region_weights = [0.25, 0.20, 0.18, 0.15, 0.12, 0.10]

# 地区业务系数：系数越高，采购频率越高
region_factors = {
    "华东": 1.25,
    "华南": 1.15,
    "华北": 1.05,
    "华中": 0.95,
    "西南": 0.85,
    "西北": 0.75
}

industry_list = [
    "汽车制造",
    "机械制造",
    "电子制造",
    "食品加工",
    "化工制造",
    "新能源制造"
]

industry_weights = [0.23, 0.22, 0.18, 0.12, 0.13, 0.12]

level_list = ["A", "B", "C"]
level_weights = [0.15, 0.35, 0.50]

city_by_region = {
    "华东": ["上海", "苏州", "杭州", "南京", "宁波"],
    "华南": ["广州", "深圳", "东莞", "佛山", "厦门"],
    "华北": ["北京", "天津", "石家庄", "济南", "青岛"],
    "华中": ["武汉", "长沙", "郑州", "南昌"],
    "西南": ["成都", "重庆", "贵阳", "昆明"],
    "西北": ["西安", "兰州", "银川", "乌鲁木齐"]
}


# ============================================================
# 3. 创建销售人员表 dim_salesperson
# ============================================================

salesperson_rows = []
sales_by_region = {}

sales_counter = 1

for region in regions:

    # 每个地区安排5名销售人员
    regional_sales = []

    # 第一名销售人员作为区域负责人
    manager_id = f"S{sales_counter:03d}"

    for i in range(5):

        sales_id = f"S{sales_counter:03d}"

        if i == 0:
            current_manager_id = None
            department = f"{region}销售部"
        else:
            current_manager_id = manager_id
            department = f"{region}销售部"

        hire_date = START_DATE - timedelta(
            days=int(rng.integers(365, 2500))
        )

        salesperson_rows.append({
            "sales_id": sales_id,
            "sales_name": f"销售人员{sales_counter:03d}",
            "department": department,
            "region": region,
            "hire_date": hire_date,
            "manager_id": current_manager_id
        })

        regional_sales.append(sales_id)
        sales_counter += 1

    sales_by_region[region] = regional_sales

dim_salesperson = pd.DataFrame(salesperson_rows)


# ============================================================
# 4. 创建产品表 dim_product
# ============================================================

product_categories = {
    "工业轴承": {
        "margin": (0.20, 0.35),
        "cost": (50, 1500)
    },
    "传感设备": {
        "margin": (0.30, 0.45),
        "cost": (100, 3000)
    },
    "自动化设备": {
        "margin": (0.15, 0.30),
        "cost": (500, 10000)
    },
    "电气元件": {
        "margin": (0.18, 0.32),
        "cost": (20, 1000)
    },
    "机械配件": {
        "margin": (0.12, 0.25),
        "cost": (10, 800)
    }
}

category_names = list(product_categories.keys())

brands = ["SKF", "NSK", "西门子", "施耐德", "国产品牌A", "国产品牌B"]

units = ["个", "套", "台", "件"]

product_rows = []

for i in range(1, PRODUCT_COUNT + 1):

    category = rng.choice(category_names)

    settings = product_categories[category]

    unit_cost = round(
        rng.uniform(*settings["cost"]), 2
    )

    gross_margin = rng.uniform(*settings["margin"])

    # 根据成本和目标毛利率计算标价
    list_price = round(
        unit_cost / (1 - gross_margin), 2
    )

    product_rows.append({
        "product_id": f"P{i:03d}",
        "product_name": f"{category}产品{i:03d}",
        "category": category,
        "brand": rng.choice(brands),
        "unit": rng.choice(units),
        "unit_cost": unit_cost,
        "list_price": list_price,
        "product_status": "在售"
    })

dim_product = pd.DataFrame(product_rows)


# ============================================================
# 5. 创建客户表 dim_customer
# ============================================================

customer_rows = []

first_purchase_dates = {}

customer_sales = {}

buyer_ids = [
    f"C{i:04d}" for i in range(1, BUYER_COUNT + 1)
]

# 18%的一次性采购客户
one_time_count = int(BUYER_COUNT * 0.18)

# 28%的潜在提前停止采购客户
churn_count = int(BUYER_COUNT * 0.28)

shuffled_buyers = list(rng.permutation(buyer_ids))

one_time_customers = set(shuffled_buyers[:one_time_count])

churn_customers = set(
    shuffled_buyers[
        one_time_count:one_time_count + churn_count
    ]
)

for i in range(1, CUSTOMER_COUNT + 1):

    customer_id = f"C{i:04d}"

    region = rng.choice(regions, p=region_weights)

    city = rng.choice(city_by_region[region])

    industry = rng.choice(
        industry_list, p=industry_weights
    )

    level = rng.choice(
        level_list, p=level_weights
    )

    sales_id = rng.choice(sales_by_region[region])

    customer_sales[customer_id] = sales_id

    if i <= BUYER_COUNT:

        # 有采购行为的客户
        first_date = START_DATE + timedelta(
            days=int(
                rng.integers(
                    0,
                    (END_DATE - START_DATE).days + 1
                )
            )
        )

        first_purchase_dates[customer_id] = first_date

        # 注册日期一定早于首次采购日期
        register_date = first_date - timedelta(
            days=int(rng.integers(10, 365))
        )

    else:

        # 尚未成交客户
        register_date = START_DATE + timedelta(
            days=int(
                rng.integers(
                    0,
                    (END_DATE - START_DATE).days + 1
                )
            )
        )

    credit_limits = {
        "A": (500000, 2000000),
        "B": (100000, 500000),
        "C": (20000, 100000)
    }

    customer_rows.append({
        "customer_id": customer_id,
        "customer_name": f"工业客户{customer_id}",
        "industry": industry,
        "region": region,
        "city": city,
        "customer_level": level,
        "register_date": register_date,
        "sales_id": sales_id,
        "credit_limit": round(
            rng.uniform(*credit_limits[level]), 2
        ),
        "customer_status": "未成交"
    })

dim_customer = pd.DataFrame(customer_rows)


# ============================================================
# 6. 创建订单主表 fact_order
# ============================================================

order_rows = []
order_detail_rows = []

order_counter = 1
detail_counter = 1

# 客户等级对应采购间隔（天）
purchase_intervals = {
    "A": (35, 65),
    "B": (55, 95),
    "C": (80, 140)
}

# 客户等级对应折扣
level_discounts = {
    "A": 0.12,
    "B": 0.08,
    "C": 0.04
}

# 客户等级对应采购数量系数
level_quantity_factors = {
    "A": 1.8,
    "B": 1.2,
    "C": 0.8
}

for customer in customer_rows:

    customer_id = customer["customer_id"]

    # 只为前850个成交客户生成订单
    if customer_id not in first_purchase_dates:
        continue

    region = customer["region"]
    level = customer["customer_level"]

    first_date = first_purchase_dates[customer_id]

    # 一次性采购客户只生成一笔订单
    if customer_id in one_time_customers:

        stop_date = first_date

    # 潜在提前停止采购客户
    elif customer_id in churn_customers:

        earliest_stop = first_date + timedelta(days=90)
        latest_stop = END_DATE - timedelta(days=90)

        if earliest_stop <= latest_stop:

            random_days = int(
                rng.integers(
                    0,
                    (latest_stop - earliest_stop).days + 1
                )
            )

            stop_date = earliest_stop + timedelta(
                days=random_days
            )

        else:
            stop_date = END_DATE

    # 正常持续采购客户
    else:
        stop_date = END_DATE

    current_date = first_date
    first_order = True

    while current_date <= stop_date:

        order_id = f"O{order_counter:06d}"

        # 第一笔订单一定成功
        if first_order:

            order_status = "已完成"

        else:

            days_to_end = (END_DATE - current_date).days

            if days_to_end <= 10:

                order_status = rng.choice(
                    ["已完成", "已发货", "已取消", "处理中"],
                    p=[0.55, 0.15, 0.05, 0.25]
                )

            else:

                order_status = rng.choice(
                    ["已完成", "已发货", "已取消"],
                    p=[0.82, 0.14, 0.04]
                )

        # 计算交付日期
        if order_status in ["已完成", "已发货"]:

            delivery_date = min(
                current_date + timedelta(
                    days=int(rng.integers(1, 15))
                ),
                END_DATE
            )

        else:
            delivery_date = None

        payment_terms = rng.choice(
            ["款到发货", "月结30天", "月结60天", "月结90天"],
            p=[0.25, 0.35, 0.25, 0.15]
        )

        order_rows.append({
            "order_id": order_id,
            "customer_id": customer_id,
            "order_date": current_date,
            "sales_id": customer["sales_id"],
            "order_status": order_status,
            "delivery_date": delivery_date,
            "payment_terms": payment_terms
        })

        # ====================================================
        # 7. 创建订单明细 fact_order_detail
        # ====================================================

        # 每笔订单包含1至4种不同产品
        product_count = int(rng.integers(1, 5))

        selected_indices = rng.choice(
            PRODUCT_COUNT,
            size=product_count,
            replace=False
        )

        for product_index in selected_indices:

            product = product_rows[int(product_index)]

            # 客户等级和地区共同影响采购数量
            quantity = max(
                1,
                int(
                    rng.integers(1, 51)
                    * region_factors[region]
                    * level_quantity_factors[level]
                )
            )

            unit_cost = product["unit_cost"]

            list_price = product["list_price"]

            base_discount = level_discounts[level]

            # 预留至少约3%的交易毛利空间
            max_discount = max(
                0,
                1 - (unit_cost * 1.03 / list_price)
            )

            discount_rate = min(
                max(
                    0,
                    base_discount + rng.uniform(-0.02, 0.02)
                ),
                max_discount
            )

            unit_price = round(
                list_price * (1 - discount_rate), 2
            )

            line_amount = round(
                quantity * unit_price, 2
            )

            order_detail_rows.append({
                "order_detail_id": f"D{detail_counter:07d}",
                "order_id": order_id,
                "product_id": product["product_id"],
                "quantity": quantity,
                "unit_price": unit_price,
                "discount_rate": round(discount_rate, 4),
                "unit_cost": unit_cost,
                "line_amount": line_amount
            })

            detail_counter += 1

        order_counter += 1
        first_order = False

        # 计算下一次采购日期
        min_days, max_days = purchase_intervals[level]

        interval = int(
            rng.integers(min_days, max_days + 1)
            / region_factors[region]
        )

        interval = max(15, interval)

        current_date += timedelta(days=interval)


# ============================================================
# 8. 转换为 DataFrame
# ============================================================

fact_order = pd.DataFrame(order_rows)

fact_order_detail = pd.DataFrame(order_detail_rows)


# ============================================================
# 9. 根据最近一次有效采购更新客户状态
# ============================================================

valid_orders = fact_order[
    fact_order["order_status"].isin(["已完成", "已发货"])
]

last_purchase = (
    valid_orders.groupby("customer_id")["order_date"]
    .max()
    .to_dict()
)

for index, customer in dim_customer.iterrows():

    customer_id = customer["customer_id"]

    if customer_id not in last_purchase:

        status = "未成交"

    else:

        last_date = last_purchase[customer_id]

        days_since = (END_DATE - last_date).days

        if days_since <= 90:
            status = "活跃"

        elif days_since <= 180:
            status = "流失预警"

        else:
            status = "沉睡"

    dim_customer.loc[index, "customer_status"] = status


# ============================================================
# 10. 数据质量检查
# ============================================================

# 主键唯一性检查
assert dim_customer["customer_id"].is_unique
assert dim_product["product_id"].is_unique
assert dim_salesperson["sales_id"].is_unique
assert fact_order["order_id"].is_unique
assert fact_order_detail["order_detail_id"].is_unique

# 外键完整性检查
assert set(fact_order["customer_id"]).issubset(
    set(dim_customer["customer_id"])
)

assert set(fact_order["sales_id"]).issubset(
    set(dim_salesperson["sales_id"])
)

assert set(fact_order_detail["order_id"]).issubset(
    set(fact_order["order_id"])
)

assert set(fact_order_detail["product_id"]).issubset(
    set(dim_product["product_id"])
)

# 订单明细金额检查
expected_amount = (
    fact_order_detail["quantity"]
    * fact_order_detail["unit_price"]
).round(2)

assert np.allclose(
    fact_order_detail["line_amount"],
    expected_amount
)

# 客户注册日期早于首次采购日期
for customer_id, first_date in first_purchase_dates.items():

    register_date = dim_customer.loc[
        dim_customer["customer_id"] == customer_id,
        "register_date"
    ].iloc[0]

    assert register_date <= first_date

# 客户和销售人员所属地区一致
customer_sales_check = dim_customer.merge(
    dim_salesperson[["sales_id", "region"]],
    on="sales_id",
    suffixes=("_customer", "_sales")
)

assert (
    customer_sales_check["region_customer"]
    == customer_sales_check["region_sales"]
).all()


# ============================================================
# 11. 保存五张 CSV 数据表
# ============================================================

tables = {
    "dim_customer.csv": dim_customer,
    "dim_product.csv": dim_product,
    "dim_salesperson.csv": dim_salesperson,
    "fact_order.csv": fact_order,
    "fact_order_detail.csv": fact_order_detail
}

for filename, dataframe in tables.items():

    file_path = OUTPUT_DIR / filename

    dataframe.to_csv(
        file_path,
        index=False,
        encoding="utf-8-sig"
    )

    print(f"已生成：{file_path}")


# ============================================================
# 12. 打印数据生成结果
# ============================================================

valid_order_ids = set(valid_orders["order_id"])

valid_details = fact_order_detail[
    fact_order_detail["order_id"].isin(valid_order_ids)
]

total_sales = valid_details["line_amount"].sum()

total_cost = (
    valid_details["quantity"]
    * valid_details["unit_cost"]
).sum()

gross_profit = total_sales - total_cost

gross_margin = (
    gross_profit / total_sales
    if total_sales > 0 else 0
)

print("\n========== 数据生成完成 ==========")

print("客户数量：", len(dim_customer))
print("产品数量：", len(dim_product))
print("销售人员数量：", len(dim_salesperson))
print("订单数量：", len(fact_order))
print("订单明细数量：", len(fact_order_detail))

print("\n========== 客户状态分布 ==========")
print(dim_customer["customer_status"].value_counts())

print("\n========== 订单状态分布 ==========")
print(fact_order["order_status"].value_counts())

print("\n========== 有效销售经营数据 ==========")
print("有效订单销售额：", round(total_sales, 2))
print("销售成本：", round(total_cost, 2))
print("毛利润：", round(gross_profit, 2))
print("毛利率：", round(gross_margin * 100, 2), "%")

print("\n五张数据表已保存至：")
print(OUTPUT_DIR)

print("\n所有基础数据检查均已通过！")
