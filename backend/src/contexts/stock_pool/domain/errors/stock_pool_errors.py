"""
stock_pool_errors.py - StockPool Context Domain 層錯誤
定義股票池領域專用的錯誤類別
"""

from src.shared.errors.domain_error.domain_error import DomainError


class StockPoolDomainError(DomainError):
    """
    StockPoolDomainError - 股票池領域錯誤基底類別
    
    所有股票池相關的領域錯誤都繼承此類別
    用途：股票池領域業務邏輯錯誤
    狀態碼：422 Unprocessable Entity
    """
    pass


class StockPoolNotFoundError(StockPoolDomainError):
    """
    StockPoolNotFoundError - 股票池不存在錯誤
    
    用途：找不到指定的股票池
    狀態碼：404 Not Found
    """
    
    def __init__(self, message: str = "Stock pool not found", details=None):
        super().__init__(message, details)
    
    @property
    def status_code(self) -> int:
        return 404


class InvalidStockPoolError(StockPoolDomainError):
    """
    InvalidStockPoolError - 無效股票池錯誤
    
    用途：股票池資料不合法或違反業務規則
    狀態碼：422 Unprocessable Entity
    """
    
    def __init__(self, message: str = "Invalid stock pool", details=None):
        super().__init__(message, details)
    
    @property
    def status_code(self) -> int:
        return 422


class StockPoolUpdateError(StockPoolDomainError):
    """
    StockPoolUpdateError - 股票池更新錯誤
    
    用途：股票池更新操作失敗
    狀態碼：422 Unprocessable Entity
    """
    
    def __init__(self, message: str = "Stock pool update failed", details=None):
        super().__init__(message, details)
    
    @property
    def status_code(self) -> int:
        return 422


