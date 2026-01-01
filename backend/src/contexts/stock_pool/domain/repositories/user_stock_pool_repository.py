"""
user_stock_pool_repository.py - UserStockPool Repository 介面
定義使用者股票池儲存庫的抽象介面
"""

from abc import ABC, abstractmethod
from typing import List, Optional

from src.contexts.stock_pool.domain.entities.user_stock_pool import UserStockPool


class UserStockPoolRepository(ABC):
    """
    UserStockPool Repository 介面
    
    定義使用者股票池儲存庫的操作方法
    實作應在 Infrastructure 層提供
    
    責任：
    - 定義使用者股票池的資料存取操作
    - 提供查詢、儲存、刪除等基本 CRUD 操作
    - 支援根據使用者 ID 查詢股票池
    """
    
    @abstractmethod
    def save(self, stock_pool: UserStockPool) -> UserStockPool:
        """
        儲存使用者股票池
        
        Args:
            stock_pool: 使用者股票池實體
            
        Returns:
            儲存後的使用者股票池實體
        """
        pass
    
    @abstractmethod
    def find_by_id(self, pool_id: int) -> Optional[UserStockPool]:
        """
        根據 ID 查詢使用者股票池
        
        Args:
            pool_id: 股票池 ID（整數）
            
        Returns:
            使用者股票池實體，如果不存在則返回 None
        """
        pass
    
    @abstractmethod
    def find_by_user_id(self, user_id: int) -> List[UserStockPool]:
        """
        根據使用者 ID 查詢使用者股票池列表
        
        Args:
            user_id: 使用者 ID（整數）
            
        Returns:
            使用者股票池實體列表
        """
        pass
    
    @abstractmethod
    def find_by_user_id_and_name(
        self,
        user_id: int,
        name: str
    ) -> Optional[UserStockPool]:
        """
        根據使用者 ID 和名稱查詢使用者股票池
        
        Args:
            user_id: 使用者 ID（整數）
            name: 股票池名稱
            
        Returns:
            使用者股票池實體，如果不存在則返回 None
        """
        pass
    
    @abstractmethod
    def find_all(self) -> List[UserStockPool]:
        """
        查詢所有使用者股票池
        
        Returns:
            所有使用者股票池實體列表
        """
        pass
    
    @abstractmethod
    def delete(self, pool_id: int) -> bool:
        """
        刪除使用者股票池
        
        Args:
            pool_id: 股票池 ID（整數）
            
        Returns:
            是否刪除成功
        """
        pass


