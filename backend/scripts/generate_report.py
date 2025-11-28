"""
命令行工具：根据股票代码生成文本报表

使用示例：

    cd backend
    python scripts/generate_report.py --codes 000001 002352 --output report.txt
"""
import argparse
import asyncio
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path
from typing import List

import numpy as np
import pandas as pd

# 确保可以导入 app 包
BASE_DIR = Path(__file__).resolve().parents[1]
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from app.services.data_fetcher import DataFetcher


def format_currency(value: float) -> str:
    """格式化为带单位的字符串

    注意：输入值已经是亿元单位
    """
    if value is None:
        return "-"
    # 数据已经是亿元单位，直接格式化
    if abs(value) >= 10000:
        return f"{value / 10000:.2f} 万亿"
    if abs(value) >= 1:
        return f"{value:.2f} 亿元"
    if abs(value) >= 0.01:
        return f"{value * 100:.2f} 百万元"
    return f"{value:.4f} 亿元"


def format_percentage(value: float) -> str:
    if value is None:
        return "-"
    return f"{value:.2f}%"


async def analyze_trend(fetcher: DataFetcher, code: str):
    """基于3.5年月均价进行线性回归分析"""
    history_df = await fetcher.get_monthly_price_history(code, years=3.5)
    if history_df is None or history_df.empty:
        return None

    if "日期" not in history_df.columns or "收盘" not in history_df.columns:
        return None

    monthly = history_df.copy()
    monthly["日期"] = pd.to_datetime(monthly["日期"])
    monthly = monthly.sort_values("日期").reset_index(drop=True)

    if len(monthly) < 6:
        return None

    x = np.arange(len(monthly))
    y = monthly["收盘"].values
    slope, intercept = np.polyfit(x, y, 1)
    predicted = slope * x + intercept
    residuals = y - predicted

    current_residual = residuals[-1]
    percentile = float((residuals <= current_residual).sum() / len(residuals))

    date_index = monthly["日期"].dt.to_pydatetime()
    if hasattr(date_index, "tolist"):
        dates_list = date_index.tolist()
    else:
        dates_list = list(date_index)

    chart_lines = build_ascii_trend_chart(dates_list, y, predicted)

    table_lines = [
        "趋势线分析（3.5年，按月均价）",
        "+--------------------+----------------+--------------------------+",
        "| 指标               | 数值           | 说明                     |",
        f"| 观测月数           | {len(monthly):>14} | 历史月度样本数量         |",
        f"| 斜率               | {slope:>14.2f} | 每月均价变化（元/月）    |",
        f"| 当前月均价         | {y[-1]:>14.2f} | 最近完整月平均收盘价     |",
        f"| 趋势线对应价       | {predicted[-1]:>14.2f} | 回归趋势线价位         |",
        f"| 偏离（实际-趋势）  | {current_residual:>14.2f} | 高/低于趋势线幅度   |",
        f"| 趋势分位           | {percentile*100:>13.1f}% | 历史偏离百分位        |",
        "+--------------------+----------------+--------------------------+",
    ]

    return {
        "table": table_lines,
        "chart": chart_lines,
    }


def build_ascii_trend_chart(dates, actual, trend):
    """返回简单的文本可视化（* 实际, - 趋势）"""
    last = min(12, len(actual))
    sample_dates = dates[-last:]
    sample_actual = actual[-last:]
    sample_trend = trend[-last:]

    min_val = float(min(sample_actual.min(), sample_trend.min()))
    max_val = float(max(sample_actual.max(), sample_trend.max()))
    if np.isclose(min_val, max_val):
        max_val = min_val + 1.0
    width = 42

    chart = ["ASCII 可视化（* 实际, - 趋势）："]
    for dt, act, trd in zip(sample_dates, sample_actual, sample_trend):
        actual_pos = int((act - min_val) / (max_val - min_val) * (width - 1))
        trend_pos = int((trd - min_val) / (max_val - min_val) * (width - 1))
        row = [" "] * width
        if actual_pos == trend_pos:
            row[actual_pos] = "◆"
        else:
            row[trend_pos] = "-"
            row[actual_pos] = "*"
        label = dt.strftime("%Y-%m")
        chart.append(f"{label} | {''.join(row)} |")

    chart.append(f"区间：{min_val:.2f} - {max_val:.2f}")
    return chart


async def generate_report(
    codes: List[str], output: str, chunk_size: int, enable_trend: bool = False
) -> None:
    fetcher = DataFetcher()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    total = len(codes)
    processed = 0

    output_path = Path(output)
    header = [
        f"股票财务报表 ({timestamp})",
        "=" * 80,
        "",
    ]
    output_path.write_text("\n".join(header), encoding="utf-8")

    for start in range(0, total, chunk_size):
        chunk = codes[start : start + chunk_size]
        lines: List[str] = []

        for raw_code in chunk:
            code = raw_code.strip()
            if not code:
                continue
            lines.append(f"股票代码：{code}")
            lines.append("-" * 80)
            try:
                stock = await fetcher.get_stock_info(code)

                basic = stock.get("basic_info", {}) or {}
                price = stock.get("price", {}) or {}
                financials = stock.get("financials", {}) or {}
                indicators = financials.get("indicators", {}) or {}
                stability = financials.get("profitability_stability", {}) or {}

                # 基本信息
                lines.append(f"名称：{basic.get('name', '未知')}")
                current_price = price.get('current_price', 0)
                if current_price == 0.0 and price.get('error'):
                    # 价格获取失败，显示错误信息
                    lines.append(f"当前价格：获取失败 ({price.get('error', '未知错误')})")
                    lines.append(f"涨跌幅：- (涨跌额：-)")
                else:
                    lines.append(f"当前价格：{current_price:.2f}")
                    lines.append(
                        f"涨跌幅：{format_percentage(price.get('change_percent', 0))} "
                        f"(涨跌额：{price.get('change', 0):.2f})"
                    )
                lines.append("")

                # 财务指标
                latest = indicators.get("latest", {}) if isinstance(indicators, dict) else {}
                if latest:
                    lines.append("核心指标（最新年度）：")
                    lines.append(f"  ROE：{format_percentage(latest.get('roe'))}")
                    lines.append(f"  自由现金流：{format_currency(latest.get('fcf'))}")
                    lines.append(f"  资产负债率：{format_percentage(latest.get('debt_ratio'))}")
                    lines.append("")
                else:
                    lines.append("核心指标：暂无数据")
                    lines.append("")

                # 盈利能力稳定性
                if stability:
                    lines.append("盈利能力稳定性：")
                    lines.append(f"  平均增长率：{format_percentage(stability.get('avg_growth_rate'))}")
                    lines.append(f"  稳定性评分：{stability.get('stability_score', 0):.2f}")
                    lines.append(f"  是否稳定：{'是' if stability.get('is_stable') else '否'}")
                    lines.append("")

                # 历史财务数据
                fin_rows = financials.get("data", []) if isinstance(financials, dict) else []
                if fin_rows:
                    lines.append("近几年财务数据：")
                    for row in fin_rows[:5]:
                        year = row.get("year", "----")
                        revenue = format_currency(row.get("revenue"))
                        profit = format_currency(row.get("net_profit"))
                        cash_flow = format_currency(row.get("operating_cash_flow"))
                        total_assets = format_currency(row.get("total_assets"))
                        total_liabilities = format_currency(row.get("total_liabilities"))
                        lines.append(
                            f"  {year}: 营收={revenue} 净利润={profit} "
                            f"经营现金流={cash_flow} 总资产={total_assets} 总负债={total_liabilities}"
                        )
                    lines.append("")
                else:
                    lines.append("财务数据：暂无")
                    lines.append("")

                if enable_trend:
                    trend_result = await analyze_trend(fetcher, code)
                    if trend_result:
                        lines.extend(trend_result["table"])
                        lines.extend(trend_result["chart"])
                        lines.append("")
                    else:
                        lines.append("趋势线分析：暂无可用的历史数据")
                        lines.append("")

            except Exception as exc:
                lines.append(f"[错误] 获取数据失败：{exc}")
                lines.append("")
            lines.append("")

        with output_path.open("a", encoding="utf-8") as f:
            f.write("\n".join(lines))
            f.write("\n")

        processed += len(chunk)
        print(f"[进度] 已完成 {processed}/{total} 支股票，输出文件：{output_path}")

    print(f"[完成] 报表已生成：{output_path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="生成股票财务报表（TXT）")
    parser.add_argument(
        "--codes",
        nargs="+",
        help="股票代码列表，例如 000001 002352",
    )
    parser.add_argument(
        "--codes-file",
        help="包含股票代码的文本文件（可与 --codes 同时使用）",
    )
    parser.add_argument(
        "--output",
        default="stock_report.txt",
        help="输出文件路径（默认：stock_report.txt）",
    )
    parser.add_argument(
        "--chunk-size",
        type=int,
        default=5,
        help="每批处理的股票数量（默认 5）",
    )
    parser.add_argument(
        "--enable-trend",
        action="store_true",
        help="开启3.5年月度趋势线分析（默认关闭）",
    )
    args = parser.parse_args()

    import re

    code_list: List[str] = []

    if args.codes:
        code_list.extend(args.codes)

    if args.codes_file:
        path = Path(args.codes_file)
        if not path.exists():
            parser.error(f"指定的代码文件不存在：{path}")
        text = path.read_text(encoding="utf-8")
        for line in text.splitlines():
            # 优先匹配形如 “名称: 600000.SH”
            if ":" in line:
                code = line.split(":", 1)[1].strip()
            else:
                code = line.strip()
            # 提取6位数字代码
            match = re.search(r"\b(\d{6})\b", code)
            if match:
                code_list.append(match.group(1))

    # 去重并保持顺序
    seen = set()
    unique_codes = []
    for code in code_list:
        normalized = code.strip()
        if not normalized:
            continue
        # 去掉后缀
        if normalized.endswith(".SH") or normalized.endswith(".SZ"):
            normalized = normalized[:-3]
        if normalized not in seen:
            seen.add(normalized)
            unique_codes.append(normalized)

    if not unique_codes:
        parser.error("请使用 --codes 或 --codes-file 指定至少一个股票代码")

    chunk_size = max(1, args.chunk_size)
    asyncio.run(
        generate_report(
            unique_codes,
            args.output,
            chunk_size,
            enable_trend=args.enable_trend,
        )
    )


if __name__ == "__main__":
    main()

