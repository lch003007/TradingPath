"""
market_data_service.py - MarketData Service 介面
定義市場資料服務的抽象介面（跨 Context 服務）
"""

from abc import ABC, abstractmethod


class MarketDataService(ABC):
    """
    MarketData Service 介面
    
    定義市場資料服務的操作方法
    用於跨 Context 調用 MarketDataContext 的服務
    實作應在 Infrastructure 層提供（作為外部服務適配器）
    """
    
    @abstractmethod
    def get_field_value(
        self,
        symbol: str,
        field_name: str
    ) -> float:
        """
        取得欄位值
        
        Args:
            symbol: 股票代碼
            field_name: 欄位名稱
            
        Returns:
            欄位值
            
        Raises:
            ValueError: 如果欄位不存在或無法取得值
        """
        pass








