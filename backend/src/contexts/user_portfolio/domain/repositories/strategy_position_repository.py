"""
strategy_position_repository.py - StrategyPosition Repository 介面
定義策略持倉儲存庫的抽象介面
"""

from abc import ABC, abstractmethod
from typing import List, Optional

from src.contexts.user_portfolio.domain.entities.strategy_position import StrategyPosition


class StrategyPositionRepository(ABC):
    """
    StrategyPosition Repository 介面
    
    定義策略持倉儲存庫的操作方法
    實作應在 Infrastructure 層提供
    
    責任：
    - 定義策略持倉的資料存取操作
    - 提供查詢、儲存、更新、刪除等基本 CRUD 操作
    """
    
    @abstractmethod
    def save(self, position: StrategyPosition) -> StrategyPosition:
        """
        儲存策略持倉
        
        Args:
            position: 策略持倉實體
            
        Returns:
            儲存後的策略持倉實體
        """
        pass
    
    @abstractmethod
    def find_by_id(self, position_id: int) -> Optional[StrategyPosition]:
        """
        根據 ID 查詢策略持倉
        
        Args:
            position_id: 持倉 ID（整數）
            
        Returns:
            策略持倉實體，如果不存在則返回 None
        """
        pass
    
    @abstractmethod
    def find_by_strategy_and_symbol(
        self,
        strategy_id: int,
        symbol: str
    ) -> Optional[StrategyPosition]:
        """
        根據策略 ID 和股票代碼查詢策略持倉
        
        Args:
            strategy_id: 策略 ID（整數）
            symbol: 股票代碼
            
        Returns:
            策略持倉實體，如果不存在則返回 None
        """
        pass
    
    @abstractmethod
    def find_by_strategy_id(self, strategy_id: int) -> List[StrategyPosition]:
        """
        根據策略 ID 查詢所有持倉
        
        Args:
            strategy_id: 策略 ID（整數）
            
        Returns:
            策略持倉實體列表
        """
        pass
    
    @abstractmethod
    def find_by_user_id(self, user_id: int) -> List[StrategyPosition]:
        """
        根據使用者 ID 查詢所有持倉
        
        Args:
            user_id: 使用者 ID（整數）
            
        Returns:
            策略持倉實體列表
        """
        pass
    
    @abstractmethod
    def find_by_user_and_strategy(
        self,
        user_id: int,
        strategy_id: int
    ) -> List[StrategyPosition]:
        """
        根據使用者 ID 和策略 ID 查詢所有持倉
        
        Args:
            user_id: 使用者 ID（整數）
            strategy_id: 策略 ID（整數）
            
        Returns:
            策略持倉實體列表
        """
        pass
    
    @abstractmethod
    def find_all(self) -> List[StrategyPosition]:
        """
        查詢所有策略持倉
        
        Returns:
            所有策略持倉實體列表
        """
        pass
    
    @abstractmethod
    def delete(self, position_id: int) -> bool:
        """
        刪除策略持倉
        
        Args:
            position_id: 持倉 ID（整數）
            
        Returns:
            是否刪除成功
        """
        pass


