from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime


class StockInfo(BaseModel):
    """股票基本信息"""
    code: str
    name: str
    industry: Optional[str] = None
    market: Optional[str] = None


class FinancialData(BaseModel):
    """财务数据"""
    year: str
    revenue: float  # 营业收入
    net_profit: float  # 净利润
    total_assets: float  # 总资产
    total_liabilities: float  # 总负债
    shareholders_equity: float  # 股东权益
    operating_cash_flow: float  # 经营现金流
    capital_expenditure: float  # 资本支出


class PriceData(BaseModel):
    """价格数据"""
    code: str
    current_price: float
    change: float
    change_percent: float
    volume: float
    amount: float
    date: str
    pe: Optional[float] = None  # 市盈率
    pb: Optional[float] = None  # 市净率
    ps: Optional[float] = None  # 市销率
    market_cap: Optional[float] = None  # 总市值

