"""
测试后端 API 功能
"""
import asyncio
import sys
from app.services.data_fetcher import DataFetcher
from app.services.calculator import Calculator


async def test_data_fetcher():
    """测试数据获取功能"""
    print("=" * 50)
    print("测试数据获取功能")
    print("=" * 50)

    fetcher = DataFetcher()
    test_code = "000001"  # 平安银行

    try:
        print(f"\n1. 测试获取股票基本信息: {test_code}")
        basic_info = await fetcher._get_basic_info(test_code)
        print(f"   结果: {basic_info}")

        print(f"\n2. 测试获取价格数据: {test_code}")
        price_data = await fetcher.get_price_data(test_code)
        print(f"   当前价格: {price_data.get('current_price', 'N/A')}")
        print(f"   涨跌幅: {price_data.get('change_percent', 'N/A')}%")

        print(f"\n3. 测试获取财务数据: {test_code}")
        financials = await fetcher.get_financial_data(test_code, years=3)
        if financials.get('data'):
            print(f"   获取到 {len(financials['data'])} 年财务数据")
            print(f"   最新年份: {financials['data'][0].get('year', 'N/A')}")
        else:
            print("   警告: 未获取到财务数据")

        print(f"\n4. 测试获取完整股票信息: {test_code}")
        stock_info = await fetcher.get_stock_info(test_code)
        print(f"   股票名称: {stock_info.get('basic_info', {}).get('name', 'N/A')}")
        print(f"   价格: {stock_info.get('price', {}).get('current_price', 'N/A')}")

        print("\n[OK] 数据获取测试完成")
        return True

    except Exception as e:
        print(f"\n[ERROR] 测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_calculator():
    """测试计算功能"""
    print("\n" + "=" * 50)
    print("测试指标计算功能")
    print("=" * 50)

    calculator = Calculator()

    # 测试 ROE 计算
    print("\n1. 测试 ROE 计算")
    roe = calculator.calculate_roe(1000000, 10000000, 9000000)
    print(f"   ROE: {roe:.2f}%")

    # 测试自由现金流计算
    print("\n2. 测试自由现金流计算")
    fcf = calculator.calculate_fcf(5000000, 2000000)
    print(f"   自由现金流: {fcf:,.0f}")

    # 测试资产负债率
    print("\n3. 测试资产负债率计算")
    debt_ratio = calculator.calculate_debt_ratio(6000000, 10000000)
    print(f"   资产负债率: {debt_ratio:.2f}%")

    # 测试盈利能力稳定性
    print("\n4. 测试盈利能力稳定性分析")
    net_profits = [1000000, 1200000, 1500000, 1800000, 2000000]
    stability = calculator.calculate_profitability_stability(net_profits)
    print(f"   平均增长率: {stability['avg_growth_rate']:.2f}%")
    print(f"   稳定性评分: {stability['stability_score']:.2f}")
    print(f"   是否稳定: {stability['is_stable']}")

    print("\n[OK] 计算功能测试完成")
    return True


async def main():
    """主测试函数"""
    print("开始测试股票看板后端功能...\n")

    # 测试计算功能（同步）
    calc_ok = test_calculator()

    # 测试数据获取功能（异步）
    fetch_ok = await test_data_fetcher()

    print("\n" + "=" * 50)
    if calc_ok and fetch_ok:
        print("[SUCCESS] 所有测试通过！")
        return 0
    else:
        print("[FAILED] 部分测试失败，请检查错误信息")
        return 1


if __name__ == "__main__":
    try:
        exit_code = asyncio.run(main())
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n\n测试被用户中断")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n测试过程中发生错误: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

