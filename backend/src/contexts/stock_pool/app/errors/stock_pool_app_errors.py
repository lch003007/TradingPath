"""
stock_pool_app_errors.py - StockPool Context Application 層錯誤
定義 Use Case 專用的錯誤類別
"""

from src.shared.errors.app_error.app_error import AppError


class StockPoolAppError(AppError):
    """
    股票池應用層錯誤基底類別
    
    所有股票池相關的應用層錯誤都繼承此類別
    用途：股票池應用層業務邏輯錯誤
    狀態碼：500 Internal Server Error
    """
    
    def __init__(self, message: str = "Stock pool operation failed", details=None):
        super().__init__(message, details)
    
    @property
    def status_code(self) -> int:
        return 500


class StockPoolOperationError(StockPoolAppError):
    """
    股票池操作錯誤
    
    用途：股票池操作失敗
    狀態碼：500 Internal Server Error
    """
    
    def __init__(self, message: str = "Stock pool operation failed", details=None):
        super().__init__(message, details)


class StockPoolNotFoundError(StockPoolAppError):
    """
    股票池不存在錯誤
    
    用途：找不到指定的股票池
    狀態碼：404 Not Found
    """
    
    def __init__(self, message: str = "Stock pool not found", details=None):
        super().__init__(message, details)
    
    @property
    def status_code(self) -> int:
        return 404


class StockPoolValidationError(StockPoolAppError):
    """
    股票池驗證錯誤
    
    用途：股票池資料驗證失敗
    狀態碼：422 Unprocessable Entity
    """
    
    def __init__(self, message: str = "Stock pool validation failed", details=None):
        super().__init__(message, details)
    
    @property
    def status_code(self) -> int:
        return 422


