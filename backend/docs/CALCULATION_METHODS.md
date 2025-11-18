# 财务指标计算方法文档

本文档详细说明股票看板中各项财务指标的计算方法和逻辑。

## 目录

1. [净资产收益率（ROE）](#净资产收益率roe)
2. [盈利能力稳定性评分](#盈利能力稳定性评分)
3. [自由现金流（FCF）](#自由现金流fcf)
4. [资产负债率](#资产负债率)
5. [流动比率](#流动比率)

---

## 净资产收益率（ROE）

### 定义

净资产收益率（Return on Equity, ROE）是衡量公司利用股东权益创造利润能力的指标，反映股东投资的回报率。

### 计算公式

```
ROE = (净利润 / 平均股东权益) × 100%
```

其中：
- **净利润**：归属于母公司股东的净利润（单位：元）
- **平均股东权益**：期初股东权益和期末股东权益的平均值

```
平均股东权益 = (期初股东权益 + 期末股东权益) / 2
```

### 计算逻辑

1. **首次计算**：如果没有上一年数据，使用当期股东权益作为平均股东权益
2. **后续计算**：使用当期和上一期的股东权益计算平均值
3. **避免除零**：如果平均股东权益为0或负数，ROE 返回 0

### 代码实现

```python
def calculate_roe(self, net_profit: float, shareholders_equity: float, prev_equity: Optional[float] = None) -> float:
    """
    计算净资产收益率（ROE）

    参数:
        net_profit: 净利润
        shareholders_equity: 股东权益
        prev_equity: 上一期股东权益（可选）

    返回:
        ROE 百分比值
    """
    if prev_equity is None:
        avg_equity = shareholders_equity
    else:
        avg_equity = (shareholders_equity + prev_equity) / 2

    if avg_equity <= 0:
        return 0.0

    return (net_profit / avg_equity) * 100
```

### 评价标准

- **优秀**：ROE > 15%
- **良好**：10% < ROE ≤ 15%
- **一般**：5% < ROE ≤ 10%
- **较差**：ROE ≤ 5%

### 注意事项

- ROE 应该与行业平均水平进行比较
- 过高的 ROE 可能意味着公司使用了过多的财务杠杆
- 需要结合其他指标（如 ROA、负债率）综合判断

---

## 盈利能力稳定性评分

### 定义

盈利能力稳定性评分通过分析净利润的年增长率及其波动性，评估公司盈利能力的稳定性和可持续性。

### 计算步骤

#### 1. 计算年增长率

对于连续多年的净利润数据，计算每年的增长率：

```
增长率(i) = [(净利润(i) - 净利润(i-1)) / |净利润(i-1)|] × 100%
```

其中：
- `净利润(i)` 是第 i 年的净利润
- `净利润(i-1)` 是第 i-1 年的净利润
- 使用绝对值避免负净利润导致的异常增长

#### 2. 计算平均增长率

```
平均增长率 = Σ(增长率) / n
```

其中 n 是增长率的数量（年数 - 1）

#### 3. 计算增长率标准差

```
标准差 = √[Σ(增长率 - 平均增长率)² / n]
```

标准差反映增长率的波动程度，标准差越小，稳定性越高。

#### 4. 计算稳定性评分

```
稳定性评分 = max(0, 100 - 标准差)
```

评分范围：0-100
- 标准差越小，评分越高
- 如果平均增长率为负，评分为 0

#### 5. 判断是否稳定

```
is_stable = (平均增长率 > 0) AND (标准差 < |平均增长率| × 0.5)
```

稳定条件：
- 平均增长率为正（盈利在增长）
- 标准差小于平均增长率的 50%（波动相对较小）

### 代码实现

```python
def calculate_profitability_stability(self, net_profits: List[float]) -> Dict:
    """
    计算盈利能力稳定性

    参数:
        net_profits: 净利润列表（按时间顺序，从旧到新）

    返回:
        {
            "avg_growth_rate": 平均增长率,
            "stability_score": 稳定性评分,
            "is_stable": 是否稳定,
            "growth_rates": 各年增长率列表
        }
    """
    if len(net_profits) < 2:
        return {
            "avg_growth_rate": 0,
            "stability_score": 0,
            "is_stable": False,
            "growth_rates": []
        }

    # 计算各年增长率
    growth_rates = []
    for i in range(1, len(net_profits)):
        if net_profits[i-1] != 0:
            growth_rate = ((net_profits[i] - net_profits[i-1]) / abs(net_profits[i-1])) * 100
            growth_rates.append(growth_rate)

    if not growth_rates:
        return {
            "avg_growth_rate": 0,
            "stability_score": 0,
            "is_stable": False,
            "growth_rates": []
        }

    # 计算平均增长率和标准差
    avg_growth = np.mean(growth_rates)
    std_growth = np.std(growth_rates)

    # 稳定性评分：标准差越小，稳定性越高
    stability_score = max(0, 100 - std_growth) if avg_growth > 0 else 0

    # 判断是否稳定
    is_stable = bool(avg_growth > 0 and std_growth < abs(avg_growth) * 0.5)

    return {
        "avg_growth_rate": round(avg_growth, 2),
        "stability_score": round(stability_score, 2),
        "is_stable": is_stable,
        "growth_rates": [round(g, 2) for g in growth_rates]
    }
```

### 评价标准

- **稳定性评分 > 80**：非常稳定
- **稳定性评分 60-80**：较为稳定
- **稳定性评分 40-60**：一般稳定
- **稳定性评分 < 40**：不稳定

### 示例

假设某公司近5年净利润为：[100, 110, 120, 130, 140]（单位：亿元）

1. **计算增长率**：
   - 第1-2年：[(110-100)/100] × 100% = 10%
   - 第2-3年：[(120-110)/110] × 100% = 9.09%
   - 第3-4年：[(130-120)/120] × 100% = 8.33%
   - 第4-5年：[(140-130)/130] × 100% = 7.69%

2. **平均增长率**：(10 + 9.09 + 8.33 + 7.69) / 4 = 8.78%

3. **标准差**：约 0.95%

4. **稳定性评分**：100 - 0.95 = 99.05

5. **是否稳定**：是（平均增长率 > 0 且 标准差 < 8.78% × 0.5）

### 注意事项

- 需要至少2年的数据才能计算稳定性
- 增长率波动大（标准差大）的公司，即使平均增长率为正，也可能被认为不稳定
- 应该结合行业特点判断，某些周期性行业波动较大是正常的

---

## 自由现金流（FCF）

### 定义

自由现金流（Free Cash Flow, FCF）是公司经营活动产生的现金流减去资本支出后的剩余现金流，反映公司可用于分配给股东或进行再投资的现金。

### 计算公式

```
FCF = 经营活动产生的现金流量净额 - 资本支出
```

其中：
- **经营活动产生的现金流量净额**：公司日常经营活动产生的现金流入减去现金流出
- **资本支出**：购建固定资产、无形资产和其他长期资产支付的现金

### 代码实现

```python
def calculate_fcf(self, operating_cash_flow: float, capital_expenditure: float) -> float:
    """
    计算自由现金流

    参数:
        operating_cash_flow: 经营活动产生的现金流量净额
        capital_expenditure: 资本支出

    返回:
        自由现金流
    """
    return operating_cash_flow - capital_expenditure
```

### 评价标准

- **优秀**：FCF > 0 且持续为正
- **良好**：FCF 偶尔为负但总体为正
- **一般**：FCF 波动较大
- **较差**：FCF 持续为负

### 注意事项

- 正的自由现金流表明公司有足够的现金进行扩张或分红
- 负的自由现金流可能是公司处于扩张期，需要结合具体情况分析
- 应该关注自由现金流的趋势，而非单一年份的数据

---

## 资产负债率

### 定义

资产负债率反映公司总资产中有多少是通过负债筹集的，是衡量公司财务风险的重要指标。

### 计算公式

```
资产负债率 = (总负债 / 总资产) × 100%
```

### 代码实现

```python
def calculate_debt_ratio(self, total_liabilities: float, total_assets: float) -> float:
    """
    计算资产负债率

    参数:
        total_liabilities: 总负债
        total_assets: 总资产

    返回:
        资产负债率百分比
    """
    if total_assets <= 0:
        return 0.0

    return (total_liabilities / total_assets) * 100
```

### 评价标准

- **低风险**：资产负债率 < 30%
- **中等风险**：30% ≤ 资产负债率 < 60%
- **高风险**：资产负债率 ≥ 60%

### 注意事项

- 不同行业的合理资产负债率不同（如金融业通常较高）
- 应该与行业平均水平比较
- 需要关注资产负债率的变化趋势

---

## 流动比率

### 定义

流动比率反映公司短期偿债能力，即流动资产对流动负债的覆盖程度。

### 计算公式

```
流动比率 = 流动资产 / 流动负债
```

### 代码实现

```python
def calculate_current_ratio(self, current_assets: float, current_liabilities: float) -> float:
    """
    计算流动比率

    参数:
        current_assets: 流动资产
        current_liabilities: 流动负债

    返回:
        流动比率
    """
    if current_liabilities <= 0:
        return 0.0

    return current_assets / current_liabilities
```

### 评价标准

- **优秀**：流动比率 > 2.0
- **良好**：1.5 < 流动比率 ≤ 2.0
- **一般**：1.0 < 流动比率 ≤ 1.5
- **较差**：流动比率 ≤ 1.0

### 注意事项

- 流动比率过高可能意味着资金利用效率低
- 应该结合速动比率（扣除存货）综合判断
- 不同行业的合理流动比率不同

---

## 数据来源

本系统使用的财务数据主要来自：

1. **akshare** - 开源金融数据接口
   - `stock_financial_abstract` - 财务摘要数据
   - `stock_financial_analysis_indicator` - 财务分析指标

2. **数据字段映射**

由于不同 API 返回的字段名称可能不同，系统会尝试多种字段名称匹配：

- **营业收入**：`营业收入元`、`营业收入`、`营业总收入`
- **净利润**：`归母净利润`、`净利润`、`归属母公司股东的净利润`
- **股东权益**：`股东权益合计(总资产)`、`股东权益合计`、`所有者权益合计`
- **现金流**：`经营现金流净额`、`经营活动现金流`、`经营活动产生的现金流量净额`

---

## 更新日志

- **2025-11-18**：初始版本，包含 ROE、稳定性评分、FCF、资产负债率、流动比率的计算方法说明

