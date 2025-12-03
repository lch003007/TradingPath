"""
market_data_errors.py - MarketData Context 專屬錯誤
使用共用的錯誤系統，定義 MarketData 相關的業務錯誤
"""

from src.shared.errors.domain_error import DomainError


class StockDomainError(DomainError):
    """
    Stock Domain 錯誤基底類別
    所有 Stock 相關的業務錯誤都繼承此類別
    """
    pass


class KlineInitializationError(StockDomainError):
    """
    K 線初始化錯誤
    
    用途：K 線資料初始化失敗（例如價格資料不合法）
    狀態碼：422 Unprocessable Entity
    """
    
    def __init__(self, message: str = "Kline data initialization failed"):
        super().__init__(message)
    
    @property
    def status_code(self) -> int:
        return 422


class FundamentalInitializationError(StockDomainError):
    """
    基本面資料初始化錯誤
    
    用途：基本面資料初始化失敗（例如資料格式不合法）
    狀態碼：422 Unprocessable Entity
    """
    
    def __init__(self, message: str = "Fundamental data initialization failed"):
        super().__init__(message)
    
    @property
    def status_code(self) -> int:
        return 422


class MarketSynchronizationError(StockDomainError):
    """
    市場資料同步錯誤
    
    用途：從外部資料來源同步市場資料時發生錯誤
    狀態碼：422 Unprocessable Entity
    """
    
    def __init__(self, message: str = "Market data synchronization failed"):
        super().__init__(message)
    
    @property
    def status_code(self) -> int:
        return 422




