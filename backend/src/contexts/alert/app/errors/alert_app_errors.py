"""
alert_app_errors.py - Alert Context Application 層錯誤
定義 Use Case 專用的錯誤類別
"""

from src.shared.errors.app_error.app_error import AppError


class AlertAppError(AppError):
    """
    警報應用層錯誤基底類別
    
    所有警報相關的應用層錯誤都繼承此類別
    用途：警報應用層業務邏輯錯誤
    狀態碼：500 Internal Server Error
    """
    
    def __init__(self, message: str = "Alert operation failed", details=None):
        super().__init__(message, details)
    
    @property
    def status_code(self) -> int:
        return 500


class AlertOperationError(AlertAppError):
    """
    警報操作錯誤
    
    用途：警報操作失敗
    狀態碼：500 Internal Server Error
    """
    
    def __init__(self, message: str = "Alert operation failed", details=None):
        super().__init__(message, details)


class AlertNotFoundError(AlertAppError):
    """
    警報資源不存在錯誤
    
    用途：找不到指定的警報資源
    狀態碼：404 Not Found
    """
    
    def __init__(self, message: str = "Alert resource not found", details=None):
        super().__init__(message, details)
    
    @property
    def status_code(self) -> int:
        return 404


class AlertValidationError(AlertAppError):
    """
    警報驗證錯誤
    
    用途：警報資料驗證失敗
    狀態碼：422 Unprocessable Entity
    """
    
    def __init__(self, message: str = "Alert validation failed", details=None):
        super().__init__(message, details)
    
    @property
    def status_code(self) -> int:
        return 422


