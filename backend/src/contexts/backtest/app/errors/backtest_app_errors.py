"""
backtest_app_errors.py - Backtest Context Application 層錯誤
定義 Use Case 專用的錯誤類別
"""

from src.shared.errors.app_error.app_error import AppError


class BacktestAppError(AppError):
    """
    回測應用層錯誤基底類別
    
    所有回測相關的應用層錯誤都繼承此類別
    用途：回測應用層業務邏輯錯誤
    狀態碼：500 Internal Server Error
    """
    
    def __init__(self, message: str = "Backtest operation failed", details=None):
        super().__init__(message, details)
    
    @property
    def status_code(self) -> int:
        return 500


class BacktestOperationError(BacktestAppError):
    """
    回測操作錯誤
    
    用途：回測操作失敗
    狀態碼：500 Internal Server Error
    """
    
    def __init__(self, message: str = "Backtest operation failed", details=None):
        super().__init__(message, details)


class BacktestNotFoundError(BacktestAppError):
    """
    回測資源不存在錯誤
    
    用途：找不到指定的回測資源
    狀態碼：404 Not Found
    """
    
    def __init__(self, message: str = "Backtest resource not found", details=None):
        super().__init__(message, details)
    
    @property
    def status_code(self) -> int:
        return 404


class BacktestValidationError(BacktestAppError):
    """
    回測驗證錯誤
    
    用途：回測資料驗證失敗
    狀態碼：422 Unprocessable Entity
    """
    
    def __init__(self, message: str = "Backtest validation failed", details=None):
        super().__init__(message, details)
    
    @property
    def status_code(self) -> int:
        return 422

