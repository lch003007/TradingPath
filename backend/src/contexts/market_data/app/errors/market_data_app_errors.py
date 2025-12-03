"""
market_data_app_errors.py - MarketData Context Application 層錯誤
定義 Use Case 專用的錯誤類別
"""

from src.shared.errors.app_error.app_error import AppError
from src.shared.errors.system_error.internal_error import InternalError


class MarketDataSyncError(AppError):
    """
    市場資料同步錯誤
    
    用途：市場資料同步操作失敗
    狀態碼：500 Internal Server Error
    """
    
    def __init__(self, message: str = "Market data synchronization failed", details=None):
        super().__init__(message, details)
    
    @property
    def status_code(self) -> int:
        return 500


class StockInitializationError(MarketDataSyncError):
    """
    股票初始化錯誤
    
    用途：股票列表初始化失敗
    狀態碼：500 Internal Server Error
    """
    
    def __init__(self, message: str = "Stock initialization failed", details=None):
        super().__init__(message, details)


class KlineSyncError(MarketDataSyncError):
    """
    K 線同步錯誤
    
    用途：K 線資料同步失敗
    狀態碼：500 Internal Server Error
    """
    
    def __init__(self, message: str = "Kline synchronization failed", details=None):
        super().__init__(message, details)


class FundamentalSyncError(MarketDataSyncError):
    """
    基本面同步錯誤
    
    用途：基本面資料同步失敗
    狀態碼：500 Internal Server Error
    """
    
    def __init__(self, message: str = "Fundamental synchronization failed", details=None):
        super().__init__(message, details)




