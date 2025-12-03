"""
screening_errors.py - Screening Context Domain 層錯誤
定義選股領域專用的錯誤類別
"""

from src.shared.errors.domain_error.domain_error import DomainError


class ScreeningDomainError(DomainError):
    """
    ScreeningDomainError - 選股領域錯誤基底類別
    
    所有選股相關的領域錯誤都繼承此類別
    用途：選股領域業務邏輯錯誤
    狀態碼：422 Unprocessable Entity
    """
    pass


class StockSelectionError(ScreeningDomainError):
    """
    StockSelectionError - 選股錯誤
    
    用途：選股操作失敗
    狀態碼：422 Unprocessable Entity
    """
    
    def __init__(self, message: str = "Stock selection failed", details=None):
        super().__init__(message, details)
    
    @property
    def status_code(self) -> int:
        return 422


class InvalidSelectionCriteriaError(ScreeningDomainError):
    """
    InvalidSelectionCriteriaError - 無效選股條件錯誤
    
    用途：選股條件不合法或違反業務規則
    狀態碼：422 Unprocessable Entity
    """
    
    def __init__(self, message: str = "Invalid selection criteria", details=None):
        super().__init__(message, details)
    
    @property
    def status_code(self) -> int:
        return 422


class UserStockPoolError(ScreeningDomainError):
    """
    UserStockPoolError - 使用者股票池錯誤
    
    用途：使用者股票池操作失敗
    狀態碼：422 Unprocessable Entity
    """
    
    def __init__(self, message: str = "User stock pool operation failed", details=None):
        super().__init__(message, details)
    
    @property
    def status_code(self) -> int:
        return 422


class SelectionInvariantError(ScreeningDomainError):
    """
    SelectionInvariantError - 選股結果不變條件錯誤
    
    用途：選股結果違反不變條件（例如 symbols 為空）
    狀態碼：422 Unprocessable Entity
    """
    
    def __init__(self, message: str = "Selection result invariant violation", details=None):
        super().__init__(message, details)
    
    @property
    def status_code(self) -> int:
        return 422


