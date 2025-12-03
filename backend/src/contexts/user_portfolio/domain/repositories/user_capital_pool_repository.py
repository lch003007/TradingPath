"""
user_capital_pool_repository.py - UserCapitalPool Repository 介面
定義使用者資金池儲存庫的抽象介面
"""

from abc import ABC, abstractmethod
from typing import List, Optional

from src.contexts.user_portfolio.domain.entities.user_capital_pool import UserCapitalPool


class UserCapitalPoolRepository(ABC):
    """
    UserCapitalPool Repository 介面
    
    定義使用者資金池儲存庫的操作方法
    實作應在 Infrastructure 層提供
    
    責任：
    - 定義使用者資金池的資料存取操作
    - 提供查詢、儲存、更新等基本 CRUD 操作
    """
    
    @abstractmethod
    def save(self, capital_pool: UserCapitalPool) -> UserCapitalPool:
        """
        儲存使用者資金池
        
        Args:
            capital_pool: 使用者資金池實體
            
        Returns:
            儲存後的使用者資金池實體
        """
        pass
    
    @abstractmethod
    def find_by_id(self, pool_id: str) -> Optional[UserCapitalPool]:
        """
        根據 ID 查詢使用者資金池
        
        Args:
            pool_id: 資金池 ID
            
        Returns:
            使用者資金池實體，如果不存在則返回 None
        """
        pass
    
    @abstractmethod
    def find_by_user_id(self, user_id: str) -> Optional[UserCapitalPool]:
        """
        根據使用者 ID 查詢使用者資金池
        
        Args:
            user_id: 使用者 ID
            
        Returns:
            使用者資金池實體，如果不存在則返回 None
        """
        pass
    
    @abstractmethod
    def find_all(self) -> List[UserCapitalPool]:
        """
        查詢所有使用者資金池
        
        Returns:
            所有使用者資金池實體列表
        """
        pass
    
    @abstractmethod
    def delete(self, pool_id: str) -> bool:
        """
        刪除使用者資金池
        
        Args:
            pool_id: 資金池 ID
            
        Returns:
            是否刪除成功
        """
        pass


