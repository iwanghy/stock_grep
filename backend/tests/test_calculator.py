"""
Calculator 模块单元测试
"""
import unittest
from app.services.calculator import Calculator


class TestCalculator(unittest.TestCase):
    """测试指标计算功能"""

    def setUp(self):
        """设置测试环境"""
        self.calculator = Calculator()

    def test_calculate_roe(self):
        """测试 ROE 计算"""
        # 测试基本 ROE 计算
        roe = self.calculator.calculate_roe(
            net_profit=1000000,  # 净利润 100万
            shareholders_equity=10000000,  # 股东权益 1000万
            prev_equity=None
        )
        self.assertAlmostEqual(roe, 10.0, places=2)

        # 测试使用平均净资产
        roe_avg = self.calculator.calculate_roe(
            net_profit=1000000,
            shareholders_equity=10000000,
            prev_equity=9000000
        )
        # 平均净资产 = (1000万 + 900万) / 2 = 950万
        # ROE = 100万 / 950万 * 100 = 10.53%
        self.assertAlmostEqual(roe_avg, 10.53, places=2)

        # 测试零净资产
        roe_zero = self.calculator.calculate_roe(
            net_profit=1000000,
            shareholders_equity=0,
            prev_equity=None
        )
        self.assertEqual(roe_zero, 0.0)

    def test_calculate_fcf(self):
        """测试自由现金流计算"""
        # 正常情况
        fcf = self.calculator.calculate_fcf(
            operating_cash_flow=5000000,  # 经营现金流 500万
            capital_expenditure=2000000   # 资本支出 200万
        )
        self.assertEqual(fcf, 3000000)  # 自由现金流 = 300万

        # 负现金流
        fcf_negative = self.calculator.calculate_fcf(
            operating_cash_flow=1000000,
            capital_expenditure=3000000
        )
        self.assertEqual(fcf_negative, -2000000)

    def test_calculate_debt_ratio(self):
        """测试资产负债率计算"""
        # 正常情况
        debt_ratio = self.calculator.calculate_debt_ratio(
            total_liabilities=6000000,  # 总负债 600万
            total_assets=10000000       # 总资产 1000万
        )
        self.assertEqual(debt_ratio, 60.0)

        # 零资产
        debt_ratio_zero = self.calculator.calculate_debt_ratio(
            total_liabilities=6000000,
            total_assets=0
        )
        self.assertEqual(debt_ratio_zero, 0.0)

    def test_calculate_current_ratio(self):
        """测试流动比率计算"""
        # 正常情况
        current_ratio = self.calculator.calculate_current_ratio(
            current_assets=5000000,      # 流动资产 500万
            current_liabilities=2000000  # 流动负债 200万
        )
        self.assertEqual(current_ratio, 2.5)

        # 零流动负债
        current_ratio_zero = self.calculator.calculate_current_ratio(
            current_assets=5000000,
            current_liabilities=0
        )
        self.assertEqual(current_ratio_zero, 0.0)

    def test_calculate_profitability_stability(self):
        """测试盈利能力稳定性分析"""
        # 稳定增长的情况
        net_profits = [1000000, 1200000, 1500000, 1800000, 2000000]
        stability = self.calculator.calculate_profitability_stability(net_profits)

        self.assertIn('avg_growth_rate', stability)
        self.assertIn('stability_score', stability)
        self.assertIn('is_stable', stability)
        self.assertIn('growth_rates', stability)

        # 应该识别为稳定增长
        self.assertTrue(stability['is_stable'])
        self.assertGreater(stability['avg_growth_rate'], 0)

        # 不稳定增长的情况
        unstable_profits = [1000000, 500000, 2000000, 300000, 1500000]
        unstable = self.calculator.calculate_profitability_stability(unstable_profits)
        # 波动大，可能不稳定
        self.assertIsInstance(unstable['is_stable'], bool)

        # 数据不足的情况
        short_profits = [1000000]
        short_stability = self.calculator.calculate_profitability_stability(short_profits)
        self.assertFalse(short_stability['is_stable'])
        self.assertEqual(short_stability['avg_growth_rate'], 0)

    def test_calculate_all_indicators(self):
        """测试计算所有指标"""
        # 模拟财务数据
        financial_data = [
            {
                'year': '2020',
                'revenue': 100000000,
                'net_profit': 10000000,
                'total_assets': 200000000,
                'total_liabilities': 100000000,
                'shareholders_equity': 100000000,
                'operating_cash_flow': 15000000,
                'capital_expenditure': 5000000
            },
            {
                'year': '2021',
                'revenue': 120000000,
                'net_profit': 12000000,
                'total_assets': 220000000,
                'total_liabilities': 110000000,
                'shareholders_equity': 110000000,
                'operating_cash_flow': 18000000,
                'capital_expenditure': 6000000
            }
        ]

        result = self.calculator.calculate_all_indicators(financial_data)

        self.assertIn('indicators', result)
        self.assertIn('profitability_stability', result)
        self.assertIn('latest', result)

        # 检查指标数量
        self.assertEqual(len(result['indicators']), 2)

        # 检查第一个指标
        first_indicator = result['indicators'][0]
        self.assertEqual(first_indicator['year'], '2020')
        self.assertIn('roe', first_indicator)
        self.assertIn('fcf', first_indicator)
        self.assertIn('debt_ratio', first_indicator)

        # 检查最新指标
        self.assertIn('roe', result['latest'])
        self.assertIn('fcf', result['latest'])


if __name__ == '__main__':
    unittest.main()

