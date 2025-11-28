from fastapi import APIRouter, HTTPException
from typing import Optional
import logging
from app.services.data_fetcher import DataFetcher
from app.services.calculator import Calculator
from app.utils.errors import DataFetchError, ErrorCode, get_error_message

router = APIRouter()
data_fetcher = DataFetcher()
calculator = Calculator()
logger = logging.getLogger(__name__)


@router.get("/stock/{code}")
async def get_stock_info(code: str):
    """获取单股票详细信息"""
    try:
        # 获取基本信息、财务数据、价格数据
        stock_info = await data_fetcher.get_stock_info(code)
        return stock_info
    except DataFetchError as e:
        logger.error(f"获取股票 {code} 信息失败：{e.message}", exc_info=True)
        error_dict = e.to_dict()
        status_code = 503 if e.code in [ErrorCode.DATA_SOURCE_UNAVAILABLE, ErrorCode.DATA_TIMEOUT] else 500
        raise HTTPException(status_code=status_code, detail=error_dict)
    except ValueError as e:
        logger.error(f"参数错误：{e}", exc_info=True)
        error_msg = get_error_message(ErrorCode.INVALID_STOCK_CODE, {"stock_code": code})
        raise HTTPException(
            status_code=400,
            detail={
                "error": {
                    "code": ErrorCode.INVALID_STOCK_CODE.value,
                    "message": error_msg,
                    "details": {"stock_code": code}
                }
            }
        )
    except Exception as e:
        logger.error(f"获取股票 {code} 信息时发生未知错误：{e}", exc_info=True)
        error_msg = get_error_message(ErrorCode.INTERNAL_ERROR, {"stock_code": code})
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


@router.get("/stock/{code}/financials")
async def get_stock_financials(code: str, years: Optional[int] = 5):
    """获取股票财务数据"""
    try:
        if years and (years < 1 or years > 10):
            raise HTTPException(
                status_code=400,
                detail={
                    "error": {
                        "code": ErrorCode.INVALID_PARAMETER.value,
                        "message": "参数 years 必须在 1-10 之间",
                        "details": {"years": years}
                    }
                }
            )
        financials = await data_fetcher.get_financial_data(code, years or 5)
        return financials
    except DataFetchError as e:
        logger.error(f"获取股票 {code} 财务数据失败：{e.message}", exc_info=True)
        error_dict = e.to_dict()
        status_code = 503 if e.code in [ErrorCode.DATA_SOURCE_UNAVAILABLE, ErrorCode.DATA_TIMEOUT] else 500
        raise HTTPException(status_code=status_code, detail=error_dict)
    except ValueError as e:
        logger.error(f"参数错误：{e}", exc_info=True)
        error_msg = get_error_message(ErrorCode.INVALID_STOCK_CODE, {"stock_code": code})
        raise HTTPException(
            status_code=400,
            detail={
                "error": {
                    "code": ErrorCode.INVALID_STOCK_CODE.value,
                    "message": error_msg,
                    "details": {"stock_code": code}
                }
            }
        )
    except Exception as e:
        logger.error(f"获取股票 {code} 财务数据时发生未知错误：{e}", exc_info=True)
        error_msg = get_error_message(ErrorCode.INTERNAL_ERROR, {"stock_code": code})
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


@router.get("/stock/{code}/price")
async def get_stock_price(code: str):
    """获取股票当前价格"""
    try:
        price_data = await data_fetcher.get_price_data(code)
        return price_data
    except DataFetchError as e:
        logger.error(f"获取股票 {code} 价格数据失败：{e.message}", exc_info=True)
        error_dict = e.to_dict()
        status_code = 503 if e.code in [ErrorCode.DATA_SOURCE_UNAVAILABLE, ErrorCode.DATA_TIMEOUT] else 500
        raise HTTPException(status_code=status_code, detail=error_dict)
    except ValueError as e:
        logger.error(f"参数错误：{e}", exc_info=True)
        error_msg = get_error_message(ErrorCode.INVALID_STOCK_CODE, {"stock_code": code})
        raise HTTPException(
            status_code=400,
            detail={
                "error": {
                    "code": ErrorCode.INVALID_STOCK_CODE.value,
                    "message": error_msg,
                    "details": {"stock_code": code}
                }
            }
        )
    except Exception as e:
        logger.error(f"获取股票 {code} 价格数据时发生未知错误：{e}", exc_info=True)
        error_msg = get_error_message(ErrorCode.INTERNAL_ERROR, {"stock_code": code})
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


@router.get("/stocks/search")
async def search_stocks(keyword: str):
    """搜索股票"""
    try:
        if not keyword or len(keyword.strip()) == 0:
            raise HTTPException(
                status_code=400,
                detail={
                    "error": {
                        "code": ErrorCode.MISSING_PARAMETER.value,
                        "message": "搜索关键词不能为空",
                        "details": {"keyword": keyword}
                    }
                }
            )
        results = await data_fetcher.search_stocks(keyword)
        return results
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"搜索股票时发生错误：{e}", exc_info=True)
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

