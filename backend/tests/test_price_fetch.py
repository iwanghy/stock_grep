"""简单的行情自测脚本：验证 get_price_data 是否能获取到实时价格"""
import asyncio
import sys
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parents[1]
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from app.services.data_fetcher import DataFetcher  # noqa  E402


async def main() -> None:
    fetcher = DataFetcher()
    test_codes = ["600519", "601398", "000001", "601988"]

    print(f"[自测] 开始于 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    for code in test_codes:
        print("=" * 80)
        print(f"测试股票：{code}")
        try:
            price = await fetcher.get_price_data(code)
            ok = price.get("current_price", 0) > 0
            print(f"  成功: {ok}")
            for key in ["current_price", "change", "change_percent", "volume", "amount", "source", "error"]:
                if key in price:
                    print(f"  {key}: {price[key]}")
        except Exception as exc:
            print(f"  异常：{exc}")
    print("=" * 80)
    print("[自测] 完成")


if __name__ == "__main__":
    asyncio.run(main())

