"""
user_portfolio_errors.py - UserPortfolio Context Domain 層錯誤
定義使用者投資組合領域專用的錯誤類別
"""

from src.shared.errors.domain_error.domain_error import DomainError


class UserPortfolioDomainError(DomainError):
    """
    UserPortfolioDomainError - 使用者投資組合領域錯誤基底類別
    
    所有使用者投資組合相關的領域錯誤都繼承此類別
    用途：使用者投資組合領域業務邏輯錯誤
    狀態碼：422 Unprocessable Entity
    """
    pass


class UserCapitalPoolNotFoundError(UserPortfolioDomainError):
    """
    UserCapitalPoolNotFoundError - 使用者資金池不存在錯誤
    
    用途：找不到指定的使用者資金池
    狀態碼：404 Not Found
    """
    
    def __init__(self, message: str = "User capital pool not found", details=None):
        super().__init__(message, details)
    
    @property
    def status_code(self) -> int:
        return 404


class InvalidCapitalOperationError(UserPortfolioDomainError):
    """
    InvalidCapitalOperationError - 無效資金操作錯誤
    
    用途：資金操作不合法或違反業務規則（例如：可用資金不足、已用資金不足等）
    狀態碼：422 Unprocessable Entity
    """
    
    def __init__(self, message: str = "Invalid capital operation", details=None):
        super().__init__(message, details)
    
    @property
    def status_code(self) -> int:
        return 422


class PositionNotFoundError(UserPortfolioDomainError):
    """
    PositionNotFoundError - 持倉不存在錯誤
    
    用途：找不到指定的策略持倉
    狀態碼：404 Not Found
    """
    
    def __init__(self, message: str = "Position not found", details=None):
        super().__init__(message, details)
    
    @property
    def status_code(self) -> int:
        return 404


class PositionUpdateError(UserPortfolioDomainError):
    """
    PositionUpdateError - 持倉更新錯誤
    
    用途：持倉更新操作失敗（例如：持倉數量不足、價格不合法等）
    狀態碼：422 Unprocessable Entity
    """
    
    def __init__(self, message: str = "Position update failed", details=None):
        super().__init__(message, details)
    
    @property
    def status_code(self) -> int:
        return 422


