"""
market_data_adapter.py - MarketData 外部服務適配器
實作 MarketDataService 介面，調用 MarketDataContext 的服務
"""

from datetime import date
from typing import List
from src.contexts.backtest.domain.services.market_data_service import MarketDataService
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
        # TODO: 實際實作時需要調用 MarketDataContext 的 Use Case Service
        # 例如：
        # from src.contexts.market_data.app import GetHistoricalPriceUseCase
        # use_case = GetHistoricalPriceUseCase(...)
        # result = use_case.execute(...)
        # return result.price
        
        logger.info(f"Getting price for symbol={symbol}, date={date}")
        
        # 暫時返回 0.0，實際實作時需要調用 MarketDataContext 的服務
        raise NotImplementedError("MarketDataAdapter.get_price is not yet implemented. "
                                "Please inject MarketDataContext's Use Case Service in Application layer.")
    
    def get_universe(self) -> List[str]:
        """
        取得所有可交易的股票列表（股票池）
        
        Returns:
            股票代碼列表
        """
        # TODO: 實際實作時需要調用 MarketDataContext 的 Use Case Service
        # 例如：
        # from src.contexts.market_data.app import GetStockUniverseUseCase
        # use_case = GetStockUniverseUseCase(...)
        # result = use_case.execute(...)
        # return result.symbols
        
        logger.info("Getting stock universe")
        
        # 暫時返回空列表，實際實作時需要調用 MarketDataContext 的服務
        raise NotImplementedError("MarketDataAdapter.get_universe is not yet implemented. "
                                "Please inject MarketDataContext's Use Case Service in Application layer.")

