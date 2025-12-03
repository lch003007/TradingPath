"""
user_stock_pool_adapter.py - UserStockPool 外部服務適配器
實作 UserStockPoolService 介面，調用 StockPoolContext 的服務
"""

from typing import Optional
from src.contexts.screening.domain.services.user_stock_pool_service import UserStockPoolService
from src.contexts.screening.domain.entities.user_stock_pool import UserStockPool
from src.core.logger.logger import logger


class UserStockPoolAdapter(UserStockPoolService):
    """
    UserStockPool 外部服務適配器
    
    實作 UserStockPoolService 介面
    調用 StockPoolContext 的 Application 層服務
    """
    
    def __init__(self):
        """初始化 UserStockPool 適配器"""
        # 注意：實際實作時需要注入 StockPoolContext 的 Use Case Service
        # 這裡先提供基本結構，實際調用邏輯需要在 Application 層完成依賴注入
        pass
    
    def get_pool(self, pool_id: str) -> Optional[UserStockPool]:
        """
        取得指定 ID 的使用者股票池
        
        Args:
            pool_id: 股票池 ID
            
        Returns:
            使用者股票池實體，如果不存在則返回 None
        """
        # TODO: 實際實作時需要調用 StockPoolContext 的 Use Case Service
        # 例如：
        # from src.contexts.stock_pool.app import GetUserStockPoolUseCase
        # use_case = GetUserStockPoolUseCase(...)
        # result = use_case.execute(...)
        # 然後將 StockPoolContext 的 UserStockPool 轉換為 ScreeningContext 的 UserStockPool
        # 注意：兩個 Context 的 UserStockPool 可能結構不同，需要進行轉換
        
        logger.info(f"Getting user stock pool for pool_id={pool_id}")
        
        # 暫時返回 None，實際實作時需要調用 StockPoolContext 的服務
        raise NotImplementedError("UserStockPoolAdapter.get_pool is not yet implemented. "
                                "Please inject StockPoolContext's Use Case Service in Application layer.")


