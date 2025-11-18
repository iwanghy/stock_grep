from typing import List, Dict
import numpy as np
from app.models.stock import FinancialData


class Calculator:
    """指标计算服务"""

    def calculate_roe(self, net_profit: float, shareholders_equity: float, prev_equity: float = None) -> float:
        """计算ROE（净资产收益率）

        ROE = 净利润 / 平均净资产
        如果只有当年数据，则使用当年净资产
        """
        if shareholders_equity <= 0:
            return 0.0

        if prev_equity and prev_equity > 0:
            avg_equity = (shareholders_equity + prev_equity) / 2
        else:
            avg_equity = shareholders_equity

        return (net_profit / avg_equity) * 100 if avg_equity > 0 else 0.0

    def calculate_fcf(self, operating_cash_flow: float, capital_expenditure: float) -> float:
        """计算自由现金流（FCF）

        FCF = 经营现金流 - 资本支出
        """
        return operating_cash_flow - capital_expenditure

    def calculate_debt_ratio(self, total_liabilities: float, total_assets: float) -> float:
        """计算资产负债率

        资产负债率 = 总负债 / 总资产
        """
        if total_assets <= 0:
            return 0.0
        return (total_liabilities / total_assets) * 100

    def calculate_current_ratio(self, current_assets: float, current_liabilities: float) -> float:
        """计算流动比率

        流动比率 = 流动资产 / 流动负债
        """
        if current_liabilities <= 0:
            return 0.0
        return current_assets / current_liabilities

    def calculate_profitability_stability(self, net_profits: List[float]) -> Dict:
        """分析盈利能力稳定性

        返回：
        - 平均增长率
        - 增长率标准差（稳定性指标）
        - 是否稳定增长
        """
        if len(net_profits) < 2:
            return {
                "avg_growth_rate": 0,
                "stability_score": 0,
                "is_stable": False,
                "growth_rates": []
            }

        # 计算增长率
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

        avg_growth = np.mean(growth_rates)
        std_growth = np.std(growth_rates)

        # 稳定性评分：标准差越小，稳定性越高
        # 如果平均增长率为正且标准差相对较小，则认为稳定
        stability_score = max(0, 100 - std_growth) if avg_growth > 0 else 0
        is_stable = bool(avg_growth > 0 and std_growth < abs(avg_growth) * 0.5)

        return {
            "avg_growth_rate": round(avg_growth, 2),
            "stability_score": round(stability_score, 2),
            "is_stable": is_stable,
            "growth_rates": [round(g, 2) for g in growth_rates]
        }

    def calculate_all_indicators(self, financial_data: List[Dict]) -> Dict:
        """计算所有指标"""
        if not financial_data:
            return {}

        # 按年份排序（从旧到新）
        sorted_data = sorted(financial_data, key=lambda x: x.get('year', ''))

        # 提取各年数据
        years = [d.get('year', '') for d in sorted_data]
        net_profits = [d.get('net_profit', 0) for d in sorted_data]
        revenues = [d.get('revenue', 0) for d in sorted_data]
        shareholders_equity = [d.get('shareholders_equity', 0) for d in sorted_data]
        total_liabilities = [d.get('total_liabilities', 0) for d in sorted_data]
        total_assets = [d.get('total_assets', 0) for d in sorted_data]
        operating_cash_flows = [d.get('operating_cash_flow', 0) for d in sorted_data]
        capital_expenditures = [d.get('capital_expenditure', 0) for d in sorted_data]

        # 计算各年指标
        indicators = []
        for i, data in enumerate(sorted_data):
            prev_equity = shareholders_equity[i-1] if i > 0 else None
            roe = self.calculate_roe(
                net_profits[i],
                shareholders_equity[i],
                prev_equity
            )
            fcf = self.calculate_fcf(
                operating_cash_flows[i],
                capital_expenditures[i]
            )
            debt_ratio = self.calculate_debt_ratio(
                total_liabilities[i],
                total_assets[i]
            )

            indicators.append({
                "year": years[i],
                "roe": round(roe, 2),
                "fcf": round(fcf, 2),
                "debt_ratio": round(debt_ratio, 2),
                "net_profit": net_profits[i],
                "revenue": revenues[i]
            })

        # 计算盈利能力稳定性
        profitability_stability = self.calculate_profitability_stability(net_profits)

        return {
            "indicators": indicators,
            "profitability_stability": profitability_stability,
            "latest": indicators[-1] if indicators else {}
        }

