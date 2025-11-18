"""
DataFetcher 模块单元测试
"""
import unittest
from unittest.mock import Mock, patch, AsyncMock
import pandas as pd
from app.services.data_fetcher import DataFetcher


class TestDataFetcher(unittest.IsolatedAsyncioTestCase):
    """测试数据获取功能"""

    def setUp(self):
        """设置测试环境"""
        self.fetcher = DataFetcher()
        self.test_code = "000001"

    def test_normalize_code(self):
        """测试股票代码标准化"""
        # 测试6位数字
        self.assertEqual(self.fetcher._normalize_code("000001"), "000001")

        # 测试带后缀
        self.assertEqual(self.fetcher._normalize_code("000001.SH"), "000001")
        self.assertEqual(self.fetcher._normalize_code("000001.SZ"), "000001")

        # 测试带空格
        self.assertEqual(self.fetcher._normalize_code(" 000001 "), "000001")

        # 测试小写
        self.assertEqual(self.fetcher._normalize_code("000001.sz"), "000001")

    @patch('app.services.data_fetcher.ak.stock_info_a_code_name')
    async def test_get_basic_info_success(self, mock_stock_list):
        """测试获取基本信息 - 成功情况"""
        # Mock 股票列表数据
        mock_df = pd.DataFrame({
            'code': ['000001', '000002'],
            '名称': ['平安银行', '万科A']
        })
        mock_stock_list.return_value = mock_df

        # 使用 mock 的 executor
        with patch.object(self.fetcher, '_run_in_executor', new_callable=AsyncMock) as mock_exec:
            mock_exec.return_value = mock_df

            result = await self.fetcher._get_basic_info("000001")

            self.assertEqual(result['code'], "000001")
            self.assertEqual(result['name'], "平安银行")

    @patch('app.services.data_fetcher.ak.stock_info_a_code_name')
    async def test_get_basic_info_not_found(self, mock_stock_list):
        """测试获取基本信息 - 未找到股票"""
        # Mock 空数据
        mock_df = pd.DataFrame({
            'code': ['000002'],
            '名称': ['万科A']
        })

        with patch.object(self.fetcher, '_run_in_executor', new_callable=AsyncMock) as mock_exec:
            mock_exec.return_value = mock_df

            result = await self.fetcher._get_basic_info("999999")

            self.assertEqual(result['code'], "999999")
            self.assertEqual(result['name'], "未知")

    @patch('app.services.data_fetcher.ak.stock_info_a_code_name')
    async def test_get_basic_info_exception(self, mock_stock_list):
        """测试获取基本信息 - 异常情况"""
        with patch.object(self.fetcher, '_run_in_executor', new_callable=AsyncMock) as mock_exec:
            mock_exec.side_effect = Exception("网络错误")

            result = await self.fetcher._get_basic_info("000001")

            self.assertEqual(result['code'], "000001")
            self.assertEqual(result['name'], "未知")

    def test_process_financial_data(self):
        """测试财务数据处理"""
        # 创建模拟的财务数据 DataFrame
        mock_df = pd.DataFrame({
            '日期': ['2023-12-31', '2022-12-31'],
            '营业收入': [1000000000, 900000000],
            '净利润': [100000000, 90000000],
            '总资产': [2000000000, 1800000000],
            '负债合计': [1000000000, 900000000],
            '股东权益合计': [1000000000, 900000000],
            '经营活动产生的现金流量净额': [150000000, 130000000],
            '购建固定资产、无形资产和其他长期资产支付的现金': [50000000, 40000000]
        })

        result = self.fetcher._process_financial_data(mock_df, "000001")

        self.assertEqual(result['code'], "000001")
        self.assertIn('data', result)
        self.assertEqual(len(result['data']), 2)

        # 检查第一条数据
        first_data = result['data'][0]
        self.assertEqual(first_data['year'], '2023')
        self.assertEqual(first_data['revenue'], 1000000000)
        self.assertEqual(first_data['net_profit'], 100000000)

    def test_process_financial_data_empty(self):
        """测试处理空财务数据"""
        empty_df = pd.DataFrame()
        result = self.fetcher._process_financial_data(empty_df, "000001")

        self.assertEqual(result['code'], "000001")
        self.assertEqual(len(result['data']), 0)

    async def test_get_price_data_success(self):
        """测试获取价格数据 - 成功情况"""
        # Mock 实时行情数据
        mock_df = pd.DataFrame({
            '代码': ['000001'],
            '最新价': [10.50],
            '涨跌额': [0.30],
            '涨跌幅': [2.94],
            '成交量': [1000000],
            '成交额': [10500000],
            '市盈率-动态': [8.5],
            '市净率': [1.2],
            '市销率': [0.5],
            '总市值': [20000000000]
        })

        with patch.object(self.fetcher, '_run_in_executor', new_callable=AsyncMock) as mock_exec, \
             patch.object(self.fetcher, '_get_indicators', new_callable=AsyncMock) as mock_indicators:
            # 第一次调用返回实时数据
            mock_exec.return_value = mock_df
            # Mock 技术指标
            mock_indicators.return_value = {
                'pe': 8.5,
                'pb': 1.2,
                'ps': 0.5,
                'market_cap': 20000000000
            }

            result = await self.fetcher.get_price_data("000001")

            self.assertEqual(result['code'], "000001")
            self.assertEqual(result['current_price'], 10.50)
            self.assertEqual(result['change'], 0.30)
            self.assertAlmostEqual(result['change_percent'], 2.94, places=2)
            # 检查技术指标是否被添加
            if 'pe' in result:
                self.assertEqual(result['pe'], 8.5)
                self.assertEqual(result['pb'], 1.2)

    async def test_get_price_data_from_history(self):
        """测试从历史数据获取价格"""
        # Mock 历史数据
        mock_hist_df = pd.DataFrame({
            '日期': pd.to_datetime(['2024-01-15']),
            '收盘': [10.50],
            '涨跌额': [0.30],
            '涨跌幅': [2.94],
            '成交量': [1000000],
            '成交额': [10500000]
        })

        # Mock 实时数据为空（需要有代码列，但数据为空）
        empty_realtime = pd.DataFrame(columns=['代码', '最新价'])

        with patch.object(self.fetcher, '_run_in_executor', new_callable=AsyncMock) as mock_exec:
            # 第一次调用返回空（实时数据），第二次返回历史数据
            mock_exec.side_effect = [
                empty_realtime,  # 实时行情（空）
                mock_hist_df,    # 历史数据
                empty_realtime   # 技术指标（空，可选）
            ]

            result = await self.fetcher.get_price_data("000001")

            self.assertEqual(result['code'], "000001")
            self.assertEqual(result['current_price'], 10.50)

    async def test_get_price_data_connection_error(self):
        """测试获取价格数据 - 网络错误"""
        with patch.object(self.fetcher, '_run_in_executor', new_callable=AsyncMock) as mock_exec:
            # 模拟重试3次都失败
            mock_exec.side_effect = Exception("Connection aborted")

            result = await self.fetcher.get_price_data("000001")

            # 应该返回占位数据
            self.assertEqual(result['code'], "000001")
            self.assertEqual(result['current_price'], 0.0)
            self.assertIn('error', result)

    @patch('app.services.data_fetcher.ak.stock_info_a_code_name')
    async def test_search_stocks(self, mock_stock_list):
        """测试搜索股票"""
        mock_df = pd.DataFrame({
            'code': ['000001', '000002', '600000'],
            '名称': ['平安银行', '万科A', '浦发银行']
        })

        with patch.object(self.fetcher, '_run_in_executor', new_callable=AsyncMock) as mock_exec:
            mock_exec.return_value = mock_df

            # 测试按代码搜索
            results = await self.fetcher.search_stocks("000001")
            self.assertGreater(len(results), 0)

            # 测试按名称搜索
            results = await self.fetcher.search_stocks("平安")
            self.assertGreater(len(results), 0)

    async def test_search_stocks_exception(self):
        """测试搜索股票 - 异常情况"""
        with patch.object(self.fetcher, '_run_in_executor', new_callable=AsyncMock) as mock_exec:
            mock_exec.side_effect = Exception("网络错误")

            results = await self.fetcher.search_stocks("000001")
            self.assertEqual(results, [])


if __name__ == '__main__':
    unittest.main()

