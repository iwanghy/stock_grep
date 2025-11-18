import requests
from typing import Dict, List, Optional
import streamlit as st

# 后端 API 地址
API_BASE_URL = "http://localhost:8000/api"


class APIClient:
    """API 客户端封装"""

    @staticmethod
    def _make_request(method: str, endpoint: str, **kwargs) -> Optional[Dict]:
        """发送 HTTP 请求"""
        url = f"{API_BASE_URL}{endpoint}"
        try:
            if method.upper() == "GET":
                response = requests.get(url, params=kwargs.get("params"), timeout=30)
            elif method.upper() == "POST":
                response = requests.post(url, json=kwargs.get("json"), timeout=30)
            else:
                raise ValueError(f"不支持的 HTTP 方法: {method}")

            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            st.error(f"API 请求失败: {str(e)}")
            return None

    @staticmethod
    def get_stock_info(code: str) -> Optional[Dict]:
        """获取股票详细信息"""
        return APIClient._make_request("GET", f"/stock/{code}")

    @staticmethod
    def get_financials(code: str, years: int = 5) -> Optional[Dict]:
        """获取财务数据"""
        return APIClient._make_request("GET", f"/stock/{code}/financials", params={"years": years})

    @staticmethod
    def get_price(code: str) -> Optional[Dict]:
        """获取价格数据"""
        return APIClient._make_request("GET", f"/stock/{code}/price")

    @staticmethod
    def search_stocks(keyword: str) -> List[Dict]:
        """搜索股票"""
        result = APIClient._make_request("GET", "/stocks/search", params={"keyword": keyword})
        return result if result else []

    @staticmethod
    def compare_stocks(codes: List[str]) -> Optional[Dict]:
        """对比多个股票"""
        if len(codes) < 2:
            st.warning("至少需要2个股票代码进行对比")
            return None
        if len(codes) > 10:
            st.warning("最多支持10个股票同时对比")
            return None
        return APIClient._make_request("POST", "/stocks/compare", json={"codes": codes})

