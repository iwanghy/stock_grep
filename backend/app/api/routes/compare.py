from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List
from app.services.data_fetcher import DataFetcher
from app.services.calculator import Calculator

router = APIRouter()
data_fetcher = DataFetcher()
calculator = Calculator()


class CompareRequest(BaseModel):
    codes: List[str]


@router.post("/stocks/compare")
async def compare_stocks(request: CompareRequest):
    """多股票对比"""
    try:
        if len(request.codes) < 2:
            raise HTTPException(status_code=400, detail="至少需要2个股票代码进行对比")

        if len(request.codes) > 10:
            raise HTTPException(status_code=400, detail="最多支持10个股票同时对比")

        comparison_data = []
        for code in request.codes:
            stock_data = await data_fetcher.get_stock_info(code)
            comparison_data.append(stock_data)

        return {
            "codes": request.codes,
            "data": comparison_data
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

