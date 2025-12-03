"""
user_stock_pool_repository.py - UserStockPool Repository 介面
定義使用者股票池儲存庫介面
"""

from abc import ABC, abstractmethod
from typing import Optional, List

from src.contexts.screening.domain.entities.user_stock_pool import UserStockPool


class UserStockPoolRepository(ABC):
    """
    UserStockPoolRepository 介面
    
    定義使用者股票池的資料存取操作
    此介面在 Domain 層定義，實作在 Infrastructure 層
    
    責任：
    - 定義使用者股票池的 CRUD 操作
    - 提供查詢方法（根據 ID、使用者 ID 等）
    - 不包含業務邏輯，只定義資料存取契約
    """
    
    @abstractmethod
    def find_by_id(self, pool_id: str) -> Optional[UserStockPool]:
        """
        根據股票池 ID 查詢使用者股票池
        
        Args:
            pool_id: 股票池 ID
            
        Returns:
            使用者股票池實體，如果不存在則返回 None
        """
        pass
    
    @abstractmethod
    def find_by_user_id(self, user_id: str) -> List[UserStockPool]:
        """
        根據使用者 ID 查詢所有使用者股票池
        
        Args:
            user_id: 使用者 ID
            
        Returns:
            使用者股票池實體列表
        """
        pass
    
    @abstractmethod
    def save(self, stock_pool: UserStockPool) -> UserStockPool:
        """
        儲存使用者股票池（新增或更新）
        
        Args:
            stock_pool: 要儲存的使用者股票池實體
            
        Returns:
            儲存後的使用者股票池實體
        """
        pass
    
    @abstractmethod
    def delete(self, pool_id: str) -> bool:
        """
        刪除使用者股票池
        
        Args:
            pool_id: 股票池 ID
            
        Returns:
            是否成功刪除
        """
        pass


