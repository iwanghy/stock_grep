from fastapi import APIRouter, HTTPException
from typing import Optional
from app.services.data_fetcher import DataFetcher
from app.services.calculator import Calculator

router = APIRouter()
data_fetcher = DataFetcher()
calculator = Calculator()


@router.get("/stock/{code}")
async def get_stock_info(code: str):
    """获取单股票详细信息"""
    try:
        # 获取基本信息、财务数据、价格数据
        stock_info = await data_fetcher.get_stock_info(code)
        return stock_info
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stock/{code}/financials")
async def get_stock_financials(code: str, years: Optional[int] = 5):
    """获取股票财务数据"""
    try:
        financials = await data_fetcher.get_financial_data(code, years)
        return financials
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stock/{code}/price")
async def get_stock_price(code: str):
    """获取股票当前价格"""
    try:
        price_data = await data_fetcher.get_price_data(code)
        return price_data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stocks/search")
async def search_stocks(keyword: str):
    """搜索股票"""
    try:
        results = await data_fetcher.search_stocks(keyword)
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

