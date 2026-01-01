"""
market_data_source.py - Market Data Source 介面
定義市場資料來源介面（用於同步外部資料）
"""

from abc import ABC, abstractmethod
from datetime import date
from typing import List, Optional
from ..entities.stock import Stock
from ..entities.kline_daily import KlineDaily
from ..entities.fundamental_record import FundamentalRecord
from ..entities.value_objects import MarketStockSnapshot


class MarketDataSource(ABC):
    """
    Market Data Source 介面
    
    定義從外部資料來源取得市場資料的契約
    實作類別應該在 infra 層提供
    用於同步外部市場資料到本地資料庫
    """
    
    @abstractmethod
    def get_available_stocks(self) -> MarketStockSnapshot:
        """
        取得可用的股票清單快照
        
        Returns:
            市場股票清單快照
            
        Raises:
            MarketSynchronizationError: 無法取得股票清單
        """
        pass
    
    @abstractmethod
    def get_stock_info(self, symbol: str) -> Optional[Stock]:
        """
        取得股票基本資訊
        
        Args:
            symbol: 股票代碼
            
        Returns:
            股票實體，如果不存在則回傳 None
            
        Raises:
            MarketSynchronizationError: 無法取得股票資訊
        """
        pass
    
    @abstractmethod
    def get_kline_data(
        self,
        symbol: str,
        start_date: date,
        end_date: date
    ) -> List[KlineDaily]:
        """
        取得 K 線資料
        
        Args:
            symbol: 股票代碼
            start_date: 開始日期
            end_date: 結束日期
            
        Returns:
            K 線資料列表
            
        Raises:
            MarketSynchronizationError: 無法取得 K 線資料
        """
        pass
    
    @abstractmethod
    def get_fundamental_data(
        self,
        symbol: str,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None
    ) -> List[FundamentalRecord]:
        """
        取得基本面資料
        
        Args:
            symbol: 股票代碼
            start_date: 開始日期（可選）
            end_date: 結束日期（可選）
            
        Returns:
            基本面資料列表
            
        Raises:
            MarketSynchronizationError: 無法取得基本面資料
        """
        pass
    
    @abstractmethod
    def get_latest_kline(self, symbol: str) -> Optional[KlineDaily]:
        """
        取得最新的 K 線資料
        
        Args:
            symbol: 股票代碼
            
        Returns:
            最新的 K 線實體，如果不存在則回傳 None
            
        Raises:
            MarketSynchronizationError: 無法取得 K 線資料
        """
        pass
    
    @abstractmethod
    def get_latest_fundamental(self, symbol: str) -> Optional[FundamentalRecord]:
        """
        取得最新的基本面資料
        
        Args:
            symbol: 股票代碼
            
        Returns:
            最新的基本面實體，如果不存在則回傳 None
            
        Raises:
            MarketSynchronizationError: 無法取得基本面資料
        """
        pass
    
    @abstractmethod
    def get_kline_data_batch(
        self,
        symbols: List[str],
        start_date: date,
        end_date: date
    ) -> List[KlineDaily]:
        """
        批次取得多個股票的 K 線資料
        
        Args:
            symbols: 股票代碼列表
            start_date: 開始日期
            end_date: 結束日期
            
        Returns:
            K 線資料列表（所有股票的資料合併在一起）
            
        Raises:
            MarketSynchronizationError: 無法取得 K 線資料
        """
        pass




