"""
market_data_service.py - MarketDataService 介面
定義市場資料服務的抽象介面
"""

from abc import ABC, abstractmethod
from datetime import date
from typing import List, Dict


class MarketDataService(ABC):
    """
    MarketDataService 介面
    
    定義市場資料服務的操作方法
    實作應在 Infrastructure 層提供（透過 Adapter 或其他方式）
    
    責任：
    - 提供市場資料的查詢方法
    - 確保資料存取的一致性
    
    注意：此服務用於取得市場資料（價格、股票列表等）
    實際的市場資料可能在其他 Context（如 MarketData）中定義
    此處僅定義介面，實作時需要透過 Adapter 或其他方式取得市場資料
    """
    
    @abstractmethod
    def get_price(self, symbol: str, date: date) -> float:
        """
        取得指定股票在指定日期的價格
        
        Args:
            symbol: 股票代碼
            date: 日期
            
        Returns:
            股票價格（> 0）
            
        Raises:
            ValueError: 如果股票代碼不存在或日期無效
        """
        pass
    
    @abstractmethod
    def get_kline_fields(self, symbol: str, date: date) -> dict:
        """
        取得指定股票在指定日期的 OHLCV 欄位
        
        Returns:
            {
                "open": float,
                "high": float,
                "low": float,
                "close": float,
                "volume": float
            } 或 None（如果資料不存在，例如假日）
        Raises:
            ValueError: 如果欄位無效（但資料不存在時應返回 None，不拋出異常）
        """
        pass
    
    @abstractmethod
    def get_kline_fields_batch(self, symbol: str, start_date: date, end_date: date) -> Dict[date, dict]:
        """
        批次取得指定股票在指定日期範圍內的所有 OHLCV 欄位
        
        Args:
            symbol: 股票代碼
            start_date: 開始日期（包含）
            end_date: 結束日期（包含）
            
        Returns:
            字典，key 為 date，value 為 {
                "open": float,
                "high": float,
                "low": float,
                "close": float,
                "volume": float
            }
            只有存在資料的日期會包含在字典中（假日等會自動跳過）
        """
        pass
    
    @abstractmethod
    def get_universe(self) -> List[str]:
        """
        取得所有可交易的股票列表（股票池）
        
        Returns:
            股票代碼列表
        """
        pass
    
    @abstractmethod
    def get_universe_by_exchanges(self, exchanges: List[str]) -> List[str]:
        """
        根據交易所列表取得可交易的股票列表
        
        Args:
            exchanges: 交易所代碼列表（例如 ['NASDAQ', 'NYSE']）
        
        Returns:
            股票代碼列表（只包含 is_active=True 的股票）
        """
        pass
    
    @abstractmethod
    def get_kline_fields_batch_multi_symbols(
        self,
        symbols: List[str],
        start_date: date,
        end_date: date
    ) -> Dict[str, Dict[date, dict]]:
        """
        批次取得多個股票在指定日期範圍內的所有 OHLCV 欄位
        
        Args:
            symbols: 股票代碼列表
            start_date: 開始日期（包含）
            end_date: 結束日期（包含）
            
        Returns:
            字典，key 為 symbol，value 為字典（key 為 date，value 為 OHLCV 欄位）
            只有存在資料的日期會包含在字典中（假日等會自動跳過）
        """
        pass

