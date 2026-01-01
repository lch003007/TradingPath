"""
strategy_group_repository.py - StrategyGroup Repository 介面
定義策略群組儲存庫的抽象介面
"""

from abc import ABC, abstractmethod
from typing import List, Optional

from src.contexts.strategy_language.domain.entities.strategy_group import StrategyGroup


class StrategyGroupRepository(ABC):
    """
    StrategyGroup Repository 介面
    
    定義策略群組儲存庫的操作方法
    實作應在 Infrastructure 層提供
    """
    
    @abstractmethod
    def save(self, group: StrategyGroup) -> StrategyGroup:
        """
        儲存策略群組
        
        Args:
            group: 策略群組實體
            
        Returns:
            儲存後的策略群組實體
        """
        pass
    
    @abstractmethod
    def find_by_id(self, group_id: int) -> Optional[StrategyGroup]:
        """
        根據 ID 查詢策略群組
        
        Args:
            group_id: 群組 ID（整數）
            
        Returns:
            策略群組實體，如果不存在則返回 None
        """
        pass
    
    @abstractmethod
    def find_all(self) -> List[StrategyGroup]:
        """
        查詢所有策略群組
        
        Returns:
            所有策略群組實體列表
        """
        pass
    
    @abstractmethod
    def delete(self, group_id: int) -> bool:
        """
        刪除策略群組
        
        Args:
            group_id: 群組 ID（整數）
            
        Returns:
            是否刪除成功
        """
        pass








