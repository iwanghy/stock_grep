import os

import akshare as ak
import pandas as pd
import requests
from typing import Dict, List, Optional
from datetime import datetime, timedelta
import asyncio
import logging
from concurrent.futures import ThreadPoolExecutor
from app.utils.cache import Cache
from app.utils.validator import FinancialDataValidator

try:
    import tushare as ts  # type: ignore
except ImportError:  # pragma: no cover
    ts = None

logger = logging.getLogger(__name__)
cache = Cache()
executor = ThreadPoolExecutor(max_workers=5)

# 单位转换常量：元转亿元
YUAN_TO_YIYUAN = 100000000

_tushare_token = os.environ.get("TUSHARE_TOKEN")
_tushare_pro = None
if ts and _tushare_token:
    try:
        ts.set_token(_tushare_token)
        _tushare_pro = ts.pro_api()
        logger.info("Tushare pro_api 初始化成功")
    except Exception as _ts_exc:  # pragma: no cover
        logger.warning(f"Tushare 初始化失败：{_ts_exc}")
        _tushare_pro = None


class DataFetcher:
    """数据获取服务"""

    def _run_in_executor(self, func):
        """在线程池中运行同步函数"""
        loop = asyncio.get_event_loop()
        return loop.run_in_executor(executor, func)

    async def get_stock_info(self, code: str) -> Dict:
        """获取股票完整信息"""
        # 标准化股票代码（去除后缀，统一格式）
        normalized_code = self._normalize_code(code)

        # 获取基本信息
        basic_info = await self._get_basic_info(normalized_code)

        # 获取财务数据
        financials = await self.get_financial_data(normalized_code, years=5)

        # 获取价格数据
        price_data = await self.get_price_data(normalized_code)

        return {
            "code": normalized_code,
            "basic_info": basic_info,
            "financials": financials,
            "price": price_data,
            "indicators": financials.get('indicators', {}) if isinstance(financials, dict) else {}
        }

    async def get_financial_data(self, code: str, years: int = 5) -> Dict:
        """获取财务数据"""
        cache_key = f"financials_{code}_{years}"
        cached = cache.get(cache_key)
        if cached:
            return cached

        financial_df = None

        # 方法1: 尝试 stock_financial_abstract (这个API可以获取到数据)
        try:
            financial_df = await self._run_in_executor(
                lambda: ak.stock_financial_abstract(symbol=code)
            )
            if financial_df is not None and not financial_df.empty:
                # stock_financial_abstract 返回的是转置格式，需要特殊处理
                financial_data = self._process_financial_abstract_data(financial_df, code, years)
                if financial_data and financial_data.get('data'):
                    # 计算指标
                    from app.services.calculator import Calculator
                    calculator = Calculator()
                    indicators = calculator.calculate_all_indicators(financial_data['data'])
                    financial_data['indicators'] = indicators

                    # 数据验证
                    validator = FinancialDataValidator()
                    validation_result = validator.validate_and_detect(financial_data['data'])
                    financial_data['warnings'] = validation_result.get('warnings', [])
                    financial_data['anomalies'] = validation_result.get('anomalies', [])
                    financial_data['validation_score'] = validation_result.get('validation_score', 1.0)

                    # 记录验证警告到日志
                    if validation_result.get('warnings'):
                        logger.warning(f"股票 {code} 财务数据验证警告：{validation_result['warnings']}")
                    if validation_result.get('anomalies'):
                        logger.warning(f"股票 {code} 财务数据异常：{validation_result['anomalies']}")

                    # 缓存24小时
                    cache.set(cache_key, financial_data, ttl=86400)
                    return financial_data
        except (AttributeError, Exception):
            # API不存在或失败，继续尝试其他方法
            pass

        # 方法2: 尝试 stock_financial_analysis_indicator
        if financial_df is None or (hasattr(financial_df, 'empty') and financial_df.empty):
            try:
                financial_df = await self._run_in_executor(
                    lambda: ak.stock_financial_analysis_indicator(symbol=code)
                )
                if financial_df is not None and not financial_df.empty:
                    financial_df = financial_df.head(years)
                    financial_data = self._process_financial_data(financial_df, code)
                    # 计算指标
                    from app.services.calculator import Calculator
                    calculator = Calculator()
                    indicators = calculator.calculate_all_indicators(financial_data['data'])
                    financial_data['indicators'] = indicators

                    # 数据验证
                    validator = FinancialDataValidator()
                    validation_result = validator.validate_and_detect(financial_data['data'])
                    financial_data['warnings'] = validation_result.get('warnings', [])
                    financial_data['anomalies'] = validation_result.get('anomalies', [])
                    financial_data['validation_score'] = validation_result.get('validation_score', 1.0)

                    # 记录验证警告到日志
                    if validation_result.get('warnings'):
                        logger.warning(f"股票 {code} 财务数据验证警告：{validation_result['warnings']}")
                    if validation_result.get('anomalies'):
                        logger.warning(f"股票 {code} 财务数据异常：{validation_result['anomalies']}")

                    # 缓存24小时
                    cache.set(cache_key, financial_data, ttl=86400)
                    return financial_data
            except (AttributeError, Exception):
                pass

        # 方法3: 尝试 stock_zh_a_hist_fundamental (如果存在)
        try:
            financial_df = await self._run_in_executor(
                lambda: ak.stock_zh_a_hist_fundamental(
                    symbol=code,
                    period="yearly"
                )
            )
            if financial_df is not None and not financial_df.empty:
                financial_df = financial_df.head(years)
                financial_data = self._process_financial_data(financial_df, code)
                # 计算指标
                from app.services.calculator import Calculator
                calculator = Calculator()
                indicators = calculator.calculate_all_indicators(financial_data['data'])
                financial_data['indicators'] = indicators

                # 数据验证
                validator = FinancialDataValidator()
                validation_result = validator.validate_and_detect(financial_data['data'])
                financial_data['warnings'] = validation_result.get('warnings', [])
                financial_data['anomalies'] = validation_result.get('anomalies', [])
                financial_data['validation_score'] = validation_result.get('validation_score', 1.0)

                # 记录验证警告到日志
                if validation_result.get('warnings'):
                    logger.warning(f"股票 {code} 财务数据验证警告：{validation_result['warnings']}")
                if validation_result.get('anomalies'):
                    logger.warning(f"股票 {code} 财务数据异常：{validation_result['anomalies']}")

                # 缓存24小时
                cache.set(cache_key, financial_data, ttl=86400)
                return financial_data
        except (AttributeError, Exception):
            pass

        # 所有方法都失败，返回备用数据
        return await self._get_financial_data_fallback(code, years)

    async def get_price_data(self, code: str) -> Dict:
        """获取价格数据，包含多种回退策略"""
        cache_key = f"price_{code}"
        cached = cache.get(cache_key)
        if cached:
            return cached

        price_data = None

        # 方法1: 尝试获取实时行情（AkShare）
        try:
            max_retries = 3
            for attempt in range(max_retries):
                try:
                    realtime_df = await self._run_in_executor(ak.stock_zh_a_spot_em)
                    # 尝试不同的列名匹配
                    if '代码' in realtime_df.columns:
                        stock_data = realtime_df[realtime_df['代码'] == code]
                    elif 'code' in realtime_df.columns:
                        stock_data = realtime_df[realtime_df['code'] == code]
                    else:
                        stock_data = pd.DataFrame()

                    if not stock_data.empty:
                        row = stock_data.iloc[0]
                        price_data = {
                            "code": code,
                            "current_price": float(row.get('最新价', row.get('现价', 0))),
                            "change": float(row.get('涨跌额', row.get('涨跌', 0))),
                            "change_percent": float(row.get('涨跌幅', row.get('涨跌幅%', 0))),
                            "volume": float(row.get('成交量', 0)),
                            "amount": float(row.get('成交额', 0)),
                            "date": datetime.now().strftime("%Y-%m-%d")
                        }
                        logger.info(f"股票 {code} 价格数据获取成功（实时行情）")
                        break
                except Exception as e:
                    logger.warning(f"股票 {code} 实时行情获取失败（尝试 {attempt + 1}/{max_retries}）: {e}")
                    if attempt == max_retries - 1:
                        break
                    await asyncio.sleep(2)  # 等待2秒后重试
        except Exception as e:
            logger.warning(f"股票 {code} 实时行情获取异常: {e}")

        # 方法2: 从东方财富 push2 接口获取实时价格
        if price_data is None:
            try:
                price_data = await self._get_realtime_price_from_eastmoney(code)
                if price_data:
                    logger.info(f"股票 {code} 价格数据获取成功（东方财富实时接口）")
            except Exception as e:
                logger.warning(f"股票 {code} 东方财富实时接口获取失败: {e}")

        # 方法3: 如果实时行情失败，尝试从历史数据获取最新价格（使用get_price_history的回退策略）
        if price_data is None:
            try:
                end_date = datetime.now().strftime("%Y%m%d")
                start_date = (datetime.now() - timedelta(days=10)).strftime("%Y%m%d")
                hist_df = await self.get_price_history(code, start_date, end_date)
                if not hist_df.empty:
                    latest = hist_df.iloc[-1]
                    # 尝试不同的列名
                    close_price = latest.get('收盘', latest.get('收盘价', latest.get('close', 0)))
                    change_val = latest.get('涨跌额', latest.get('涨跌', latest.get('change', 0)))
                    change_pct = latest.get('涨跌幅', latest.get('涨跌幅%', latest.get('pct_chg', 0)))
                    volume = latest.get('成交量', latest.get('volume', 0))
                    amount = latest.get('成交额', latest.get('amount', 0))
                    date_val = latest.get('日期', latest.get('date', datetime.now()))

                    if hasattr(date_val, 'strftime'):
                        date_str = date_val.strftime("%Y-%m-%d")
                    else:
                        date_str = str(date_val)

                    price_data = {
                        "code": code,
                        "current_price": float(close_price) if close_price else 0.0,
                        "change": float(change_val) if change_val else 0.0,
                        "change_percent": float(change_pct) if change_pct else 0.0,
                        "volume": float(volume) if volume else 0.0,
                        "amount": float(amount) if amount else 0.0,
                        "date": date_str
                    }
                    logger.info(f"股票 {code} 价格数据获取成功（历史数据）")
            except Exception as e:
                logger.warning(f"股票 {code} 历史数据获取失败: {e}")

        # 方法4: 尝试使用分钟数据API
        if price_data is None:
            try:
                hist_min_df = await self._run_in_executor(
                    lambda: ak.stock_zh_a_hist_min_em(
                        symbol=code,
                        period="1",
                        adjust="qfq"
                    )
                )
                if not hist_min_df.empty:
                    latest = hist_min_df.iloc[-1]
                    price_data = {
                        "code": code,
                        "current_price": float(latest.get('收盘', latest.get('收盘价', 0))),
                        "change": 0.0,  # 分钟数据可能没有涨跌额
                        "change_percent": 0.0,
                        "volume": float(latest.get('成交量', 0)),
                        "amount": float(latest.get('成交额', 0)),
                        "date": datetime.now().strftime("%Y-%m-%d")
                    }
                    logger.info(f"股票 {code} 价格数据获取成功（分钟数据）")
            except Exception as e:
                logger.warning(f"股票 {code} 分钟数据获取失败: {e}")

        # 如果所有方法都失败，返回占位数据
        if price_data is None:
            logger.error(f"股票 {code} 所有价格获取方法均失败")
            price_data = {
                "code": code,
                "current_price": 0.0,
                "change": 0.0,
                "change_percent": 0.0,
                "volume": 0.0,
                "amount": 0.0,
                "date": datetime.now().strftime("%Y-%m-%d"),
                "error": "无法获取价格数据，请稍后重试"
            }
            # 失败的数据只缓存1分钟，避免长时间缓存错误结果
            cache.set(cache_key, price_data, ttl=60)
            return price_data

        # 获取技术指标（PE、PB等）
        try:
            indicators = await self._get_indicators(code)
            price_data.update(indicators)
        except Exception:
            pass

        # 成功获取的数据缓存5分钟
        cache.set(cache_key, price_data, ttl=300)

        return price_data

    async def _get_price_from_eastmoney(self, code: str) -> Optional[Dict]:
        """从东方财富API直接获取最新价格"""
        try:
            market_prefix = "1." if code.startswith(("6", "9")) else "0."
            secid = f"{market_prefix}{code}"

            def _request():
                # 获取最近几天的数据
                end_date = datetime.now().strftime("%Y%m%d")
                start_date = (datetime.now() - timedelta(days=5)).strftime("%Y%m%d")

                url = "https://push2his.eastmoney.com/api/qt/stock/kline/get"
                params = {
                    "secid": secid,
                    "klt": 101,  # 日K线
                    "fqt": 1,    # 前复权
                    "beg": start_date,
                    "end": end_date,
                    "fields1": "f1,f2,f3,f4,f5,f6",
                    "fields2": "f51,f52,f53,f54,f55,f56,f57,f58,f59,f60,f61",
                }
                headers = {
                    "User-Agent": (
                        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                        "AppleWebKit/537.36 (KHTML, like Gecko) "
                        "Chrome/120.0 Safari/537.36"
                    )
                }
                resp = requests.get(url, params=params, headers=headers, timeout=10)
                resp.raise_for_status()
                data = resp.json().get("data", {})
                klines = data.get("klines", [])

                if not klines:
                    return None

                # 获取最新一条数据
                latest_line = klines[-1]
                parts = latest_line.split(",")
                if len(parts) < 6:
                    return None

                # 解析数据：日期,开盘,收盘,最高,最低,成交量,成交额,振幅,涨跌幅,涨跌额,换手率
                date_str = parts[0]
                close_price = float(parts[2]) if len(parts) > 2 else 0.0
                volume = float(parts[5]) if len(parts) > 5 else 0.0
                amount = float(parts[6]) if len(parts) > 6 else 0.0
                change_pct = float(parts[8]) if len(parts) > 8 else 0.0
                change_val = float(parts[9]) if len(parts) > 9 else 0.0

                return {
                    "code": code,
                    "current_price": close_price,
                    "change": change_val,
                    "change_percent": change_pct,
                    "volume": volume,
                    "amount": amount,
                    "date": date_str[:10] if len(date_str) >= 10 else datetime.now().strftime("%Y-%m-%d")
                }

            return await self._run_in_executor(_request)
        except Exception as e:
            logger.warning(f"从东方财富API获取股票 {code} 价格失败: {e}")
            return None

    async def _get_realtime_price_from_eastmoney(self, code: str) -> Optional[Dict]:
        """调用东方财富 push2 实时行情接口，提升当前价成功率"""
        market_prefix = "1" if code.startswith(("6", "9")) else "0"
        secid = f"{market_prefix}.{code}"

        def _request():
            url = "https://push2.eastmoney.com/api/qt/stock/get"
            params = {
                "fltt": "2",
                "invt": "2",
                "secid": secid,
                # 关键字段：f43=最新价*100, f47=涨跌额*100, f48=涨跌幅*100, f50=成交量(手), f51=成交额
                "fields": "f43,f44,f45,f46,f47,f48,f50,f51,f60,an,f57,f58",
            }
            headers = {
                "User-Agent": (
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/120.0 Safari/537.36"
                ),
                "Referer": "https://quote.eastmoney.com/",
            }
            resp = requests.get(url, params=params, headers=headers, timeout=10)
            resp.raise_for_status()
            return resp.json()

        try:
            response = await self._run_in_executor(_request)
            data = (response or {}).get("data")
            if not data:
                return None

            latest_price = float(data.get("f43") or 0.0)
            prev_close = float(data.get("f60") or 0.0)
            if not latest_price and prev_close:
                latest_price = prev_close

            change_val = latest_price - prev_close if prev_close else 0.0
            change_percent = (
                (change_val / prev_close) * 100 if prev_close else 0.0
            )
            volume = float(data.get("f50", 0.0)) * 10000  # 万手 -> 股
            amount = float(data.get("f51", 0.0)) * 10000  # 亿元 -> 元

            return {
                "code": code,
                "current_price": latest_price,
                "change": change_val,
                "change_percent": change_percent,
                "volume": volume,
                "amount": amount,
                "date": datetime.now().strftime("%Y-%m-%d"),
                "source": "eastmoney_rt",
            }
        except Exception as exc:
            logger.warning(f"东方财富实时行情接口请求失败：股票 {code}，原因：{exc}")
            return None

    async def search_stocks(self, keyword: str) -> List[Dict]:
        """搜索股票"""
        try:
            # 获取A股列表 - 在线程池中运行
            stock_list = await self._run_in_executor(ak.stock_info_a_code_name)

            # 搜索匹配的股票
            results = stock_list[
                stock_list['名称'].str.contains(keyword, na=False) |
                stock_list['code'].str.contains(keyword, na=False)
            ].head(20)

            return [
                {
                    "code": row['code'],
                    "name": row['名称']
                }
                for _, row in results.iterrows()
            ]
        except Exception as e:
            return []

    async def _get_basic_info(self, code: str) -> Dict:
        """获取股票基本信息"""
        try:
            stock_list = await self._run_in_executor(ak.stock_info_a_code_name)
            # 尝试不同的列名匹配
            if 'code' in stock_list.columns:
                stock_info = stock_list[stock_list['code'] == code]
            elif '代码' in stock_list.columns:
                stock_info = stock_list[stock_list['代码'] == code]
            else:
                # 尝试第一列
                first_col = stock_list.columns[0]
                stock_info = stock_list[stock_list[first_col] == code]

            if stock_info.empty:
                return {"code": code, "name": "未知"}

            row = stock_info.iloc[0]
            # 尝试不同的名称列
            name_col = None
            for col in ['名称', 'name', '股票简称', '股票名称']:
                if col in row:
                    name_col = col
                    break

            name = row[name_col] if name_col else "未知"
            return {
                "code": code,
                "name": name
            }
        except Exception:
            return {"code": code, "name": "未知"}

    async def get_price_history(self, code: str, start_date: str, end_date: str) -> pd.DataFrame:
        """获取股票历史行情（日线），包含多种策略的重试"""
        attempts = [
            ("full", "qfq"),
            ("full", ""),
            ("chunk", "qfq"),
            ("chunk", ""),
            ("tushare", "qfq"),
            ("tushare", ""),
            ("eastmoney", "qfq"),
            ("eastmoney", ""),
        ]

        for mode, adjust in attempts:
            try:
                if mode == "full":
                    df = await self._fetch_history_once(code, start_date, end_date, adjust)
                elif mode == "chunk":
                    df = await self._fetch_history_by_chunk(code, start_date, end_date, adjust)
                elif mode == "tushare":
                    df = await self._fetch_history_from_tushare(code, start_date, end_date, adjust)
                else:
                    df = await self._fetch_history_from_eastmoney(code, start_date, end_date, adjust)

                if df is not None and not df.empty:
                    logger.info(
                        f"股票 {code} 历史行情获取成功：mode={mode}, adjust={adjust or 'none'}, rows={len(df)}"
                    )
                    return df
            except Exception as exc:
                logger.warning(
                    f"获取股票 {code} 历史行情失败（mode={mode}, adjust={adjust or 'none'}）: {exc}"
                )

        logger.error(f"股票 {code} 历史行情在所有策略下均获取失败")
        return pd.DataFrame()

    async def get_monthly_price_history(self, code: str, years: float = 3.5) -> pd.DataFrame:
        """获取按月级别的历史行情，供趋势分析使用"""
        end_dt = datetime.now()
        start_dt = end_dt - timedelta(days=int(365 * years))
        start_date = start_dt.strftime("%Y%m%d")
        end_date = end_dt.strftime("%Y%m%d")

        attempts = [
            ("ak", "qfq"),
            ("ak", ""),
            ("tushare", "qfq"),
            ("tushare", ""),
            ("eastmoney", "qfq"),
            ("eastmoney", ""),
        ]

        for mode, adjust in attempts:
            try:
                if mode == "ak":
                    df = await self._run_in_executor(
                        lambda: ak.stock_zh_a_hist(
                            symbol=code,
                            period="monthly",
                            adjust=adjust or None,
                            start_date=start_date,
                            end_date=end_date,
                        )
                    )
                elif mode == "tushare":
                    df = await self._fetch_history_from_tushare(
                        code, start_date, end_date, adjust, freq="M"
                    )
                else:
                    df = await self._fetch_history_from_eastmoney(
                        code, start_date, end_date, adjust, klt=103
                    )

                if df is not None and not df.empty:
                    logger.info(
                        f"股票 {code} 月度行情获取成功：mode={mode}, adjust={adjust or 'none'}, rows={len(df)}"
                    )
                    return df
            except Exception as exc:
                logger.warning(
                    f"获取股票 {code} 月度行情失败（mode={mode}, adjust={adjust or 'none'}）: {exc}"
                )

        logger.error(f"股票 {code} 月度行情在所有策略下均获取失败")
        return pd.DataFrame()

    async def _fetch_history_once(
        self, code: str, start_date: str, end_date: str, adjust: str
    ) -> pd.DataFrame:
        """单次请求历史行情"""
        return await self._run_in_executor(
            lambda: ak.stock_zh_a_hist(
                symbol=code,
                period="daily",
                adjust=adjust or None,
                start_date=start_date,
                end_date=end_date,
            )
        )

    async def _fetch_history_by_chunk(
        self, code: str, start_date: str, end_date: str, adjust: str, chunk_days: int = 365
    ) -> pd.DataFrame:
        """按时间分段获取历史行情并合并"""
        start_dt = datetime.strptime(start_date, "%Y%m%d")
        end_dt = datetime.strptime(end_date, "%Y%m%d")
        frames = []

        cur_start = start_dt
        while cur_start <= end_dt:
            cur_end = min(cur_start + timedelta(days=chunk_days - 1), end_dt)
            logger.info(
                f"分段获取股票 {code} 历史行情：{cur_start.strftime('%Y%m%d')} - {cur_end.strftime('%Y%m%d')} (adjust={adjust or 'none'})"
            )
            try:
                chunk_df = await self._fetch_history_once(
                    code,
                    cur_start.strftime("%Y%m%d"),
                    cur_end.strftime("%Y%m%d"),
                    adjust,
                )
                if chunk_df is not None and not chunk_df.empty:
                    frames.append(chunk_df)
            except Exception as exc:
                logger.warning(
                    f"股票 {code} 分段历史行情获取失败：{cur_start.strftime('%Y%m%d')} - {cur_end.strftime('%Y%m%d')}，原因：{exc}"
                )

            cur_start = cur_end + timedelta(days=1)

        if frames:
            result = pd.concat(frames, ignore_index=True)
            if "日期" in result.columns:
                result = result.drop_duplicates(subset=["日期"]).sort_values("日期").reset_index(drop=True)
            return result
        return pd.DataFrame()

    async def _fetch_history_from_tushare(
        self, code: str, start_date: str, end_date: str, adjust: str, freq: str = "D"
    ) -> Optional[pd.DataFrame]:
        """使用 Tushare 接口兜底获取历史行情"""
        if _tushare_pro is None:
            raise RuntimeError("Tushare 未配置 token 或未安装")

        ts_code = self._to_ts_code(code)
        adj = adjust if adjust in ("qfq", "hfq") else None

        def _request():
            df = ts.pro_bar(  # type: ignore[attr-defined]
                ts_code=ts_code,
                adj=adj,
                start_date=start_date,
                end_date=end_date,
                freq=freq,
            )
            if df is None or df.empty:
                return pd.DataFrame()
            df = df.rename(
                columns={
                    "trade_date": "日期",
                    "open": "开盘",
                    "close": "收盘",
                    "high": "最高",
                    "low": "最低",
                    "vol": "成交量",
                    "amount": "成交额",
                }
            )
            df["日期"] = pd.to_datetime(df["日期"])
            df = df.sort_values("日期").reset_index(drop=True)
            return df

        return await self._run_in_executor(_request)

    def _to_ts_code(self, code: str) -> str:
        return f"{code}.SH" if code.startswith(("5", "6", "9")) else f"{code}.SZ"

    async def _fetch_history_from_eastmoney(
        self, code: str, start_date: str, end_date: str, adjust: str, klt: int = 101
    ) -> pd.DataFrame:
        """使用 Eastmoney API 兜底获取行情"""
        market_prefix = "1." if code.startswith(("6", "9")) else "0."
        secid = f"{market_prefix}{code}"
        fqt = {"qfq": 1, "hfq": 2}.get(adjust, 0)

        def _request():
            url = "https://push2his.eastmoney.com/api/qt/stock/kline/get"
            params = {
                "secid": secid,
                "klt": klt,
                "fqt": fqt,
                "beg": start_date,
                "end": end_date,
                "fields1": "f1,f2,f3,f4,f5,f6",
                "fields2": "f51,f52,f53,f54,f55,f56,f57,f58,f59,f60,f61",
            }
            headers = {
                "User-Agent": (
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/120.0 Safari/537.36"
                )
            }
            resp = requests.get(url, params=params, headers=headers, timeout=10)
            resp.raise_for_status()
            data = resp.json().get("data", {})
            klines = data.get("klines", [])
            rows = []
            for item in klines:
                parts = item.split(",")
                if len(parts) < 6:
                    continue
                rows.append(
                    {
                        "日期": parts[0],
                        "开盘": float(parts[1]),
                        "收盘": float(parts[2]),
                        "最高": float(parts[3]),
                        "最低": float(parts[4]),
                        "成交量": float(parts[5]),
                        "成交额": float(parts[6]) if len(parts) > 6 else 0.0,
                    }
                )
            df = pd.DataFrame(rows)
            if not df.empty:
                df["日期"] = pd.to_datetime(df["日期"])
                df = df.sort_values("日期").reset_index(drop=True)
            return df

        return await self._run_in_executor(_request)

    def _process_financial_data(self, df: pd.DataFrame, code: str) -> Dict:
        """处理财务数据

        注意：所有财务数据统一转换为亿元单位
        """
        # 这里需要根据akshare返回的实际字段进行调整
        # 转换为标准格式，并统一转换为亿元
        financial_list = []

        for _, row in df.iterrows():
            financial_list.append({
                "year": str(row.get('日期', row.get('报告期', '')))[:4] if '日期' in row or '报告期' in row else '',
                "revenue": (float(row.get('营业收入', 0)) if '营业收入' in row else 0) / YUAN_TO_YIYUAN,
                "net_profit": (float(row.get('净利润', 0)) if '净利润' in row else 0) / YUAN_TO_YIYUAN,
                "total_assets": (float(row.get('总资产', 0)) if '总资产' in row else 0) / YUAN_TO_YIYUAN,
                "total_liabilities": (float(row.get('负债合计', 0)) if '负债合计' in row else 0) / YUAN_TO_YIYUAN,
                "shareholders_equity": (float(row.get('股东权益合计', 0)) if '股东权益合计' in row else 0) / YUAN_TO_YIYUAN,
                "operating_cash_flow": (float(row.get('经营活动产生的现金流量净额', 0)) if '经营活动产生的现金流量净额' in row else 0) / YUAN_TO_YIYUAN,
                "capital_expenditure": (float(row.get('购建固定资产、无形资产和其他长期资产支付的现金', 0)) if '购建固定资产、无形资产和其他长期资产支付的现金' in row else 0) / YUAN_TO_YIYUAN,
            })

        return {
            "code": code,
            "data": financial_list
        }

    def _process_financial_abstract_data(self, df: pd.DataFrame, code: str, years: int) -> Dict:
        """处理 stock_financial_abstract 返回的转置格式数据

        注意：所有财务数据统一转换为亿元单位
        """
        # stock_financial_abstract 返回格式：指标在行，日期在列
        # 列名格式：['选项', '指标', '20250930', '20250630', ...]
        financial_list = []

        # 找到需要的指标行（根据实际API返回的指标名称）
        # 注意：匹配顺序很重要，更具体的名称应该放在前面
        # 注意：某些指标名称可能包含"元"字，但数据单位仍然是元，需要转换
        indicator_map = {
            '营业总收入': 'revenue',  # 第1行、第51行 - 实际API返回的字段名
            '营业收入元': 'revenue',  # 备用匹配
            '营业收入': 'revenue',    # 备用匹配（但要注意避免匹配到"每股营业收入"）
            '归母净利润': 'net_profit',  # 第0行
            '净利润': 'net_profit',   # 第3行
            '股东权益合计(总资产)': 'shareholders_equity',  # 第5行
            '股东权益合计(净资产)': 'shareholders_equity',  # 第5行 - 实际字段名
            '股东权益合计': 'shareholders_equity',
            # 现金流：注意实际字段名是"经营现金流量净额"
            '经营现金流量净额': 'operating_cash_flow',  # 第7行 - 实际字段名
            '经营现金流净额': 'operating_cash_flow',  # 备用匹配
            '经营活动现金流净额': 'operating_cash_flow',  # 备用匹配
            '经营活动现金流': 'operating_cash_flow',
            '经营活动产生的现金流量净额': 'operating_cash_flow',
            # 总资产和总负债：需要通过资产负债率和股东权益计算
            # 资产负债率 = 总负债 / 总资产
            # 总资产 = 股东权益 / (1 - 资产负债率)
            # 总负债 = 总资产 - 股东权益
        }

        # 获取日期列（排除 '选项' 和 '指标' 列）
        date_columns = [col for col in df.columns if col not in ['选项', '指标']]
        # 只取最近N年的数据（按日期倒序，只取年报数据，即12月31日的数据）
        year_end_dates = [col for col in date_columns if col.endswith('1231')]
        year_end_dates = sorted(year_end_dates, reverse=True)[:years]

        # 为每个日期创建一条记录
        for date_col in year_end_dates:
            year = date_col[:4] if len(date_col) >= 4 else ''
            record = {"year": year}

            # 遍历所有指标行
            for _, row in df.iterrows():
                indicator_name = str(row.get('指标', '')).strip()
                # 检查是否匹配指标映射
                # 注意：优先使用精确匹配，避免误匹配（如"每股营业收入"不应匹配"营业收入"）
                matched_field = None
                # 优先匹配更具体的名称（更长的键优先）
                sorted_keys = sorted(indicator_map.keys(), key=len, reverse=True)
                for key in sorted_keys:
                    # 精确匹配优先
                    if indicator_name == key:
                        matched_field = indicator_map[key]
                        break
                    # 如果精确匹配失败，对于"营业收入"等字段，使用开头匹配，但要排除"每股"等前缀
                    if key == '营业收入' and indicator_name.startswith(key) and not indicator_name.startswith('每股'):
                        matched_field = indicator_map[key]
                        break
                    # 对于其他字段，如果指标名称以key开头，也尝试匹配
                    if indicator_name.startswith(key) and key != '营业收入':
                        matched_field = indicator_map[key]
                        break

                # 特殊处理：现金流字段，如果完整匹配失败，尝试部分匹配
                # 只要同时包含'经营'、'现金流'、'净额'就认为是经营活动现金流
                if matched_field is None:
                    if '经营' in indicator_name and '现金流' in indicator_name and '净额' in indicator_name:
                        matched_field = 'operating_cash_flow'

                if matched_field:
                    value = row.get(date_col, 0)
                    # 转换为数值并统一转换为亿元
                    try:
                        if pd.notna(value) and value != '':
                            # 处理可能的字符串格式（如 "1,234.56"）
                            if isinstance(value, str):
                                value = value.replace(',', '').replace('，', '')
                            num_value = float(value) / YUAN_TO_YIYUAN  # 转换为亿元
                            # 如果字段已存在，取较大值（避免被覆盖）
                            if matched_field in record:
                                record[matched_field] = max(record[matched_field], num_value)
                            else:
                                record[matched_field] = num_value
                    except (ValueError, TypeError):
                        if matched_field not in record:
                            record[matched_field] = 0.0

            # 计算总资产和总负债（如果有资产负债率和股东权益）
            # 需要先找到资产负债率
            debt_ratio = None
            for _, row in df.iterrows():
                indicator_name = str(row.get('指标', ''))
                if '资产负债率' in indicator_name:
                    value = row.get(date_col, 0)
                    try:
                        if pd.notna(value) and value != '':
                            if isinstance(value, str):
                                value = value.replace(',', '').replace('，', '')
                            debt_ratio = float(value) / 100.0  # 转换为小数
                            break
                    except (ValueError, TypeError):
                        pass

            # 如果有资产负债率和股东权益，计算总资产和总负债
            # 注意：此时 shareholders_equity 已经是亿元单位，计算结果也是亿元
            if debt_ratio is not None and debt_ratio > 0 and 'shareholders_equity' in record:
                shareholders_equity = record['shareholders_equity']
                if shareholders_equity > 0:
                    # 总资产 = 股东权益 / (1 - 资产负债率)
                    # 注意：资产负债率可能超过1（某些金融企业），需要处理
                    if debt_ratio < 1:
                        record['total_assets'] = shareholders_equity / (1 - debt_ratio)
                        record['total_liabilities'] = record['total_assets'] - shareholders_equity
                    else:
                        # 如果资产负债率 >= 1，说明负债 >= 资产，无法准确计算
                        record['total_assets'] = 0.0
                        record['total_liabilities'] = 0.0

            # 确保所有字段都存在
            for field in ['revenue', 'net_profit', 'total_assets', 'total_liabilities',
                         'shareholders_equity', 'operating_cash_flow', 'capital_expenditure']:
                if field not in record:
                    record[field] = 0.0

            financial_list.append(record)

        return {
            "code": code,
            "data": financial_list
        }

    async def _get_financial_data_fallback(self, code: str, years: int) -> Dict:
        """备用方法获取财务数据"""
        # 可以尝试其他数据源或爬虫
        return {
            "code": code,
            "data": [],
            "error": "数据获取失败"
        }

    async def _get_indicators(self, code: str) -> Dict:
        """获取技术指标"""
        try:
            # 获取实时行情中的PE、PB等指标
            realtime_df = await self._run_in_executor(ak.stock_zh_a_spot_em)
            stock_data = realtime_df[realtime_df['代码'] == code]

            if not stock_data.empty:
                row = stock_data.iloc[0]
                return {
                    "pe": float(row.get('市盈率-动态', 0)) if '市盈率-动态' in row else None,
                    "pb": float(row.get('市净率', 0)) if '市净率' in row else None,
                    "ps": float(row.get('市销率', 0)) if '市销率' in row else None,
                    "market_cap": float(row.get('总市值', 0)) if '总市值' in row else None,
                }
        except Exception:
            pass

        return {}

    def _normalize_code(self, code: str) -> str:
        """标准化股票代码"""
        # 移除空格和特殊字符
        code = code.strip().upper()
        # 如果是6位数字，直接返回
        if code.isdigit() and len(code) == 6:
            return code
        # 如果包含后缀（如.SH, .SZ），提取数字部分
        if '.' in code:
            code = code.split('.')[0]
        return code

