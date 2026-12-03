
import pandas as pd
from pathlib import Path

data_dir = Path("data/raw")

files = [
    "dim_customer.csv",
    "dim_product.csv",
    "dim_salesperson.csv",
    "fact_order.csv",
    "fact_order_detail.csv"
]

for file in files:
    df = pd.read_csv(data_dir / file)

    print("\n" + "=" * 60)
    print("文件名称：", file)
    print("数据规模：", df.shape)
    print("字段名称：", df.columns.tolist())
    print("字段类型：")
    print(df.dtypes)
    print("前两行数据：")
    print(df.head(2).to_string(index=False))
