"""
错误处理工具模块

定义自定义异常类和错误码枚举，提供统一的错误处理机制
"""
from enum import Enum
from typing import Optional, Dict, Any


class ErrorCode(str, Enum):
    """错误码枚举"""
    # 数据获取相关错误 (1xxx)
    DATA_FETCH_FAILED = "1001"  # 数据获取失败
    DATA_SOURCE_UNAVAILABLE = "1002"  # 数据源不可用
    DATA_TIMEOUT = "1003"  # 数据获取超时
    DATA_NOT_FOUND = "1004"  # 数据未找到

    # 数据验证相关错误 (2xxx)
    DATA_VALIDATION_FAILED = "2001"  # 数据验证失败
    DATA_INVALID_FORMAT = "2002"  # 数据格式无效
    DATA_MISSING_FIELDS = "2003"  # 缺少必填字段
    DATA_ANOMALY_DETECTED = "2004"  # 检测到数据异常

    # 参数相关错误 (3xxx)
    INVALID_STOCK_CODE = "3001"  # 无效的股票代码
    INVALID_PARAMETER = "3002"  # 无效的参数
    MISSING_PARAMETER = "3003"  # 缺少参数

    # 服务相关错误 (4xxx)
    SERVICE_UNAVAILABLE = "4001"  # 服务不可用
    INTERNAL_ERROR = "4002"  # 内部错误
    RATE_LIMIT_EXCEEDED = "4003"  # 请求频率超限


class DataFetchError(Exception):
    """数据获取错误"""

    def __init__(
        self,
        message: str,
        code: ErrorCode = ErrorCode.DATA_FETCH_FAILED,
        details: Optional[Dict[str, Any]] = None,
        original_error: Optional[Exception] = None
    ):
        self.message = message
        self.code = code
        self.details = details or {}
        self.original_error = original_error
        super().__init__(self.message)

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        result = {
            "error": {
                "code": self.code.value,
                "message": self.message,
                "details": self.details
            }
        }
        if self.original_error:
            result["error"]["original_error"] = str(self.original_error)
        return result


class DataValidationError(Exception):
    """数据验证错误"""

    def __init__(
        self,
        message: str,
        code: ErrorCode = ErrorCode.DATA_VALIDATION_FAILED,
        warnings: Optional[list] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        self.message = message
        self.code = code
        self.warnings = warnings or []
        self.details = details or {}
        super().__init__(self.message)

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        return {
            "error": {
                "code": self.code.value,
                "message": self.message,
                "warnings": self.warnings,
                "details": self.details
            }
        }


def get_error_message(code: ErrorCode, context: Optional[Dict[str, Any]] = None) -> str:
    """根据错误码获取友好的错误消息"""
    context = context or {}
    stock_code = context.get("stock_code", "未知")

    messages = {
        ErrorCode.DATA_FETCH_FAILED: f"获取股票 {stock_code} 的数据失败，请稍后重试",
        ErrorCode.DATA_SOURCE_UNAVAILABLE: f"数据源暂时不可用，无法获取股票 {stock_code} 的数据。建议：1) 检查网络连接 2) 稍后重试",
        ErrorCode.DATA_TIMEOUT: f"获取股票 {stock_code} 的数据超时，请检查网络连接后重试",
        ErrorCode.DATA_NOT_FOUND: f"未找到股票 {stock_code} 的数据，请检查股票代码是否正确",
        ErrorCode.DATA_VALIDATION_FAILED: f"股票 {stock_code} 的数据验证失败，数据可能存在异常",
        ErrorCode.DATA_INVALID_FORMAT: f"股票 {stock_code} 的数据格式无效，无法解析",
        ErrorCode.DATA_MISSING_FIELDS: f"股票 {stock_code} 的数据缺少必要字段",
        ErrorCode.DATA_ANOMALY_DETECTED: f"检测到股票 {stock_code} 的数据异常，请查看详细信息",
        ErrorCode.INVALID_STOCK_CODE: f"股票代码格式无效：{stock_code}。请使用6位数字代码（如：000001）",
        ErrorCode.INVALID_PARAMETER: "请求参数无效，请检查参数格式",
        ErrorCode.MISSING_PARAMETER: "缺少必要的请求参数",
        ErrorCode.SERVICE_UNAVAILABLE: "服务暂时不可用，请稍后重试",
        ErrorCode.INTERNAL_ERROR: "服务器内部错误，请联系管理员",
        ErrorCode.RATE_LIMIT_EXCEEDED: "请求频率过高，请稍后再试",
    }

    return messages.get(code, f"发生未知错误（错误码：{code.value}）")

