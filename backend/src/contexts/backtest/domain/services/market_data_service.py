"""
market_data_service.py - MarketDataService 介面
定義市場資料服務的抽象介面
"""

from abc import ABC, abstractmethod
from datetime import date
from typing import List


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
    def get_universe(self) -> List[str]:
        """
        取得所有可交易的股票列表（股票池）
        
        Returns:
            股票代碼列表
        """
        pass

