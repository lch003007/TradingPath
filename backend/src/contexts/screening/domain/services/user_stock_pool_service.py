"""
user_stock_pool_service.py - UserStockPool Service 介面
定義使用者股票池服務介面
"""

from abc import ABC, abstractmethod
from typing import Optional

from src.contexts.screening.domain.entities.user_stock_pool import UserStockPool


class UserStockPoolService(ABC):
    """
    UserStockPoolService 介面
    
    定義使用者股票池服務的操作
    此介面在 Domain 層定義，實作在 Infrastructure 層（透過 Adapter）
    
    責任：
    - 定義取得使用者股票池的方法
    - 不包含業務邏輯，只定義服務契約
    
    使用場景：
    - 選股時需要取得使用者股票池
    - 選股時需要套用使用者股票池策略
    """
    
    @abstractmethod
    def get_pool(self, pool_id: str) -> Optional[UserStockPool]:
        """
        取得指定 ID 的使用者股票池
        
        Args:
            pool_id: 股票池 ID
            
        Returns:
            使用者股票池實體，如果不存在則返回 None
        """
        pass


