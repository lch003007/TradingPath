"""
condition_repository.py - Condition Repository 介面
定義條件儲存庫的抽象介面
"""

from abc import ABC, abstractmethod
from typing import List, Optional

from src.contexts.strategy_language.domain.entities.strategy_condition import StrategyCondition


class ConditionRepository(ABC):
    """
    Condition Repository 介面
    
    定義條件儲存庫的操作方法
    實作應在 Infrastructure 層提供
    """
    
    @abstractmethod
    def save(self, condition: StrategyCondition) -> StrategyCondition:
        """
        儲存策略條件
        
        Args:
            condition: 策略條件實體
            
        Returns:
            儲存後的策略條件實體
        """
        pass
    
    @abstractmethod
    def find_by_id(self, condition_id: int) -> Optional[StrategyCondition]:
        """
        根據 ID 查詢策略條件
        
        Args:
            condition_id: 條件 ID（整數）
            
        Returns:
            策略條件實體，如果不存在則返回 None
        """
        pass
    
    @abstractmethod
    def find_by_strategy_id(self, strategy_id: int) -> List[StrategyCondition]:
        """
        根據策略 ID 查詢條件列表
        
        Args:
            strategy_id: 策略 ID（整數）
            
        Returns:
            策略條件實體列表
        """
        pass
    
    @abstractmethod
    def find_by_logic_node_id(self, logic_node_id: int) -> Optional[StrategyCondition]:
        """
        根據邏輯節點 ID 查詢條件
        
        Args:
            logic_node_id: 邏輯節點 ID（整數）
            
        Returns:
            策略條件實體，如果不存在則返回 None
        """
        pass
    
    @abstractmethod
    def delete(self, condition_id: int) -> bool:
        """
        刪除策略條件
        
        Args:
            condition_id: 條件 ID（整數）
            
        Returns:
            是否刪除成功
        """
        pass








