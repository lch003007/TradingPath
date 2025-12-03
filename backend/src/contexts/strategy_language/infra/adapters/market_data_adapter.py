"""
market_data_adapter.py - MarketData 外部服務適配器
實作 MarketDataService 介面，調用 MarketDataContext 的服務
"""

from src.contexts.strategy_language.domain.services.market_data_service import MarketDataService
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
        # TODO: 實際實作時需要調用 MarketDataContext 的 Use Case Service
        # 例如：
        # from src.contexts.market_data.app import GetKlineDataUseCase
        # use_case = GetKlineDataUseCase(...)
        # result = use_case.execute(...)
        # return result.get_field(field_name)
        
        logger.info(f"Getting field value for symbol={symbol}, field_name={field_name}")
        
        # 暫時返回 0.0，實際實作時需要調用 MarketDataContext 的服務
        raise NotImplementedError("MarketDataAdapter.get_field_value is not yet implemented. "
                                "Please inject MarketDataContext's Use Case Service in Application layer.")





