"""
market_data_adapter.py - MarketData 外部服務適配器
實作 MarketDataService 介面，調用 MarketDataContext 的服務
"""

from typing import List, Dict, Any, Optional
from src.contexts.screening.domain.services.market_data_service import MarketDataService
from src.core.logger.logger import logger


class MarketDataAdapter(MarketDataService):
    """
    MarketData 外部服務適配器
    
    實作 MarketDataService 介面
    調用 MarketDataContext 的 Application 層服務
    """
    
    def __init__(self):
        """初始化 MarketData 適配器"""
        # 注意：實際實作時需要注入 MarketDataContext 的 Use Case Service
        # 這裡先提供基本結構，實際調用邏輯需要在 Application 層完成依賴注入
        pass
    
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
        # TODO: 實際實作時需要調用 MarketDataContext 的 Use Case Service
        # 例如：
        # from src.contexts.market_data.app import GetStockUniverseUseCase
        # use_case = GetStockUniverseUseCase(...)
        # result = use_case.execute(...)
        # return result.symbols
        
        logger.info(f"Getting universe with filters={filters}")
        
        # 暫時返回空列表，實際實作時需要調用 MarketDataContext 的服務
        raise NotImplementedError("MarketDataAdapter.get_universe is not yet implemented. "
                                "Please inject MarketDataContext's Use Case Service in Application layer.")
    
    def get_field(self, symbol: str, field: str) -> Optional[Any]:
        """
        取得指定股票的欄位值
        
        Args:
            symbol: 股票代碼
            field: 欄位名稱（例如 "close"、"volume"、"market_cap" 等）
            
        Returns:
            欄位值，如果不存在則返回 None
        """
        # TODO: 實際實作時需要調用 MarketDataContext 的 Use Case Service
        # 例如：
        # from src.contexts.market_data.app import GetStockFieldUseCase
        # use_case = GetStockFieldUseCase(...)
        # result = use_case.execute(...)
        # return result.value
        
        logger.info(f"Getting field value for symbol={symbol}, field={field}")
        
        # 暫時返回 None，實際實作時需要調用 MarketDataContext 的服務
        raise NotImplementedError("MarketDataAdapter.get_field is not yet implemented. "
                                "Please inject MarketDataContext's Use Case Service in Application layer.")


