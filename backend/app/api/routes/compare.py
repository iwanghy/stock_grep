from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List
import logging
from app.services.data_fetcher import DataFetcher
from app.services.calculator import Calculator
from app.utils.errors import DataFetchError, ErrorCode, get_error_message

router = APIRouter()
data_fetcher = DataFetcher()
calculator = Calculator()
logger = logging.getLogger(__name__)


class CompareRequest(BaseModel):
    codes: List[str]


@router.post("/stocks/compare")
async def compare_stocks(request: CompareRequest):
    """多股票对比"""
    try:
        if len(request.codes) < 2:
            raise HTTPException(
                status_code=400,
                detail={
                    "error": {
                        "code": ErrorCode.INVALID_PARAMETER.value,
                        "message": "至少需要2个股票代码进行对比",
                        "details": {"codes_count": len(request.codes)}
                    }
                }
            )

        if len(request.codes) > 10:
            raise HTTPException(
                status_code=400,
                detail={
                    "error": {
                        "code": ErrorCode.INVALID_PARAMETER.value,
                        "message": "最多支持10个股票同时对比",
                        "details": {"codes_count": len(request.codes)}
                    }
                }
            )

        comparison_data = []
        errors = []
        for code in request.codes:
            try:
                stock_data = await data_fetcher.get_stock_info(code)
                comparison_data.append(stock_data)
            except Exception as e:
                logger.warning(f"获取股票 {code} 数据失败：{e}")
                errors.append({
                    "code": code,
                    "error": str(e)
                })
                # 即使某个股票失败，也继续处理其他股票
                comparison_data.append({
                    "code": code,
                    "error": f"获取数据失败：{str(e)}"
                })

        result = {
            "codes": request.codes,
            "data": comparison_data
        }
        if errors:
            result["errors"] = errors
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"股票对比时发生未知错误：{e}", exc_info=True)
        error_msg = get_error_message(ErrorCode.INTERNAL_ERROR)
        raise HTTPException(
            status_code=500,
            detail={
                "error": {
                    "code": ErrorCode.INTERNAL_ERROR.value,
                    "message": error_msg,
                    "details": {"original_error": str(e)}
                }
            }
        )

