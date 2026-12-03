# 指标口径说明

## 1. 订单范围
仅统计订单状态为“已完成”或“已发货”的订单；“已取消”和“处理中”不计入成交经营指标。

## 2. 核心指标
| 指标 | 计算口径 |
|---|---|
| 总销售收入 | 有效订单对应明细的 `line_amount` 求和 |
| 总销售成本 | 有效订单对应明细的 `quantity × unit_cost` 求和 |
| 销售毛利润 | 总销售收入 − 总销售成本 |
| 销售毛利率 | 销售毛利润 ÷ 总销售收入 |
| 有效订单数 | 有效订单 `order_id` 去重计数 |
| 成交客户数 | 有效订单 `customer_id` 去重计数 |
| 平均订单金额 | 总销售收入 ÷ 有效订单数 |
| 平均客户销售额 | 总销售收入 ÷ 成交客户数 |

订单数和客户数采用去重计数，避免订单与明细连接后重复统计。

## 3. 客户分层与生命周期
客户等级：A、B、C。生命周期：活跃、沉睡、未成交、流失预警。项目汇总分布为活跃 458 家、沉睡 286 家、未成交 150 家、流失预警 106 家。该分类为模拟业务规则下的标签，并非通用行业标准。

## 4. Power BI 度量值示例
```dax
总销售收入 =
CALCULATE(
    SUM('industrial_b2b fact_order_detail'[line_amount]),
    'industrial_b2b fact_order'[order_status] IN {"已完成", "已发货"}
)
```

```dax
总销售成本 =
CALCULATE(
    SUMX(
        'industrial_b2b fact_order_detail',
        'industrial_b2b fact_order_detail'[quantity] *
        'industrial_b2b fact_order_detail'[unit_cost]
    ),
    'industrial_b2b fact_order'[order_status] IN {"已完成", "已发货"}
)
```

```dax
销售毛利润 = [总销售收入] - [总销售成本]
销售毛利率 = DIVIDE([销售毛利润], [总销售收入], 0)
```

## 5. 口径限制
毛利润不等于净利润；当前口径未扣除期间费用、税费、运费、折扣、退货及坏账。项目数据均为模拟数据，仅用于课程项目展示和分析方法演示。
