"""
market_data_service.py - MarketData Service 介面
定義市場資料服務介面
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional


class MarketDataService(ABC):
    """
    MarketDataService 介面
    
    定義市場資料服務的操作
    此介面在 Domain 層定義，實作在 Infrastructure 層（透過 Adapter）
    
    責任：
    - 定義取得股票宇宙（universe）的方法
    - 定義取得股票欄位值的方法
    - 不包含業務邏輯，只定義服務契約
    
    使用場景：
    - 選股時需要從市場資料服務取得股票列表
    - 選股時需要取得股票的欄位值（如價格、成交量等）
    """
    
    @abstractmethod
    def get_universe(self, filters: Dict[str, Any]) -> List[str]:
        """
        根據篩選條件取得股票宇宙（股票代碼列表）
        
        Args:
            filters: 篩選條件字典，例如：
                {
                    "min_price": 10.0,
                    "max_price": 100.0,
                    "min_volume": 1000000,
                    "sector": "Technology"
                }
            
        Returns:
            符合條件的股票代碼列表
        """
        pass
    
    @abstractmethod
    def get_field(self, symbol: str, field: str) -> Optional[Any]:
        """
        取得指定股票的欄位值
        
        Args:
            symbol: 股票代碼
            field: 欄位名稱（例如 "close"、"volume"、"market_cap" 等）
            
        Returns:
            欄位值，如果不存在則返回 None
        """
        pass


