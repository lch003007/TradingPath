"""
user_portfolio_app_errors.py - UserPortfolio Context Application 層錯誤
定義 Use Case 專用的錯誤類別
"""

from src.shared.errors.app_error.app_error import AppError


class UserPortfolioAppError(AppError):
    """
    使用者投資組合應用層錯誤基底類別
    
    所有使用者投資組合相關的應用層錯誤都繼承此類別
    用途：使用者投資組合應用層業務邏輯錯誤
    狀態碼：500 Internal Server Error
    """
    
    def __init__(self, message: str = "User portfolio operation failed", details=None):
        super().__init__(message, details)
    
    @property
    def status_code(self) -> int:
        return 500


class UserPortfolioOperationError(UserPortfolioAppError):
    """
    使用者投資組合操作錯誤
    
    用途：使用者投資組合操作失敗
    狀態碼：500 Internal Server Error
    """
    
    def __init__(self, message: str = "User portfolio operation failed", details=None):
        super().__init__(message, details)


class UserPortfolioNotFoundError(UserPortfolioAppError):
    """
    使用者投資組合不存在錯誤
    
    用途：找不到指定的使用者投資組合資源
    狀態碼：404 Not Found
    """
    
    def __init__(self, message: str = "User portfolio resource not found", details=None):
        super().__init__(message, details)
    
    @property
    def status_code(self) -> int:
        return 404


class UserPortfolioValidationError(UserPortfolioAppError):
    """
    使用者投資組合驗證錯誤
    
    用途：使用者投資組合資料驗證失敗
    狀態碼：422 Unprocessable Entity
    """
    
    def __init__(self, message: str = "User portfolio validation failed", details=None):
        super().__init__(message, details)
    
    @property
    def status_code(self) -> int:
        return 422


