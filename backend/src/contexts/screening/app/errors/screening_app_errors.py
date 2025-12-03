"""
screening_app_errors.py - Screening Context Application 層錯誤
定義 Use Case 專用的錯誤類別
"""

from src.shared.errors.app_error.app_error import AppError


class ScreeningAppError(AppError):
    """
    選股應用層錯誤基底類別
    
    所有選股相關的應用層錯誤都繼承此類別
    用途：選股應用層業務邏輯錯誤
    狀態碼：500 Internal Server Error
    """
    
    def __init__(self, message: str = "Screening operation failed", details=None):
        super().__init__(message, details)
    
    @property
    def status_code(self) -> int:
        return 500


class ScreeningOperationError(ScreeningAppError):
    """
    選股操作錯誤
    
    用途：選股操作失敗
    狀態碼：500 Internal Server Error
    """
    
    def __init__(self, message: str = "Screening operation failed", details=None):
        super().__init__(message, details)


class ScreeningValidationError(ScreeningAppError):
    """
    選股驗證錯誤
    
    用途：選股資料驗證失敗
    狀態碼：422 Unprocessable Entity
    """
    
    def __init__(self, message: str = "Screening validation failed", details=None):
        super().__init__(message, details)
    
    @property
    def status_code(self) -> int:
        return 422


class ScreeningNotFoundError(ScreeningAppError):
    """
    選股結果不存在錯誤
    
    用途：找不到指定的選股結果
    狀態碼：404 Not Found
    """
    
    def __init__(self, message: str = "Screening result not found", details=None):
        super().__init__(message, details)
    
    @property
    def status_code(self) -> int:
        return 404


