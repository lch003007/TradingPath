"""
strategy_repository.py - Strategy Repository 介面
定義策略儲存庫的抽象介面
"""

from abc import ABC, abstractmethod
from typing import List, Optional

from src.contexts.strategy_language.domain.entities.strategy import Strategy


class StrategyRepository(ABC):
    """
    Strategy Repository 介面
    
    定義策略儲存庫的操作方法
    實作應在 Infrastructure 層提供
    """
    
    @abstractmethod
    def save(self, strategy: Strategy) -> Strategy:
        """
        儲存策略
        
        Args:
            strategy: 策略實體
            
        Returns:
            儲存後的策略實體
        """
        pass
    
    @abstractmethod
    def find_by_id(self, strategy_id: int) -> Optional[Strategy]:
        """
        根據 ID 查詢策略
        
        Args:
            strategy_id: 策略 ID（整數）
            
        Returns:
            策略實體，如果不存在則返回 None
        """
        pass
    
    @abstractmethod
    def find_all(self) -> List[Strategy]:
        """
        查詢所有策略
        
        Returns:
            所有策略實體列表
        """
        pass
    
    @abstractmethod
    def soft_delete(self, strategy_id: int) -> bool:
        """
        軟刪除策略（設定 deleted_at）
        
        Args:
            strategy_id: 策略 ID（整數）
            
        Returns:
            是否刪除成功
        """
        pass








