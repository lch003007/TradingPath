"""
logic_tree_repository.py - LogicTree Repository 介面
定義邏輯樹儲存庫的抽象介面
"""

from abc import ABC, abstractmethod
from typing import List, Optional

from src.contexts.strategy_language.domain.entities.value_objects.logic_tree_node import LogicTreeNode


class LogicTreeRepository(ABC):
    """
    LogicTree Repository 介面
    
    定義邏輯樹儲存庫的操作方法
    實作應在 Infrastructure 層提供
    """
    
    @abstractmethod
    def save(self, node: LogicTreeNode) -> LogicTreeNode:
        """
        儲存邏輯樹節點
        
        Args:
            node: 邏輯樹節點實體
            
        Returns:
            儲存後的邏輯樹節點實體
        """
        pass
    
    @abstractmethod
    def find_by_id(self, node_id: int) -> Optional[LogicTreeNode]:
        """
        根據 ID 查詢邏輯樹節點
        
        Args:
            node_id: 節點 ID（整數）
            
        Returns:
            邏輯樹節點實體，如果不存在則返回 None
        """
        pass
    
    @abstractmethod
    def find_by_parent_id(self, parent_id: int) -> List[LogicTreeNode]:
        """
        根據父節點 ID 查詢子節點列表
        
        Args:
            parent_id: 父節點 ID（整數）
            
        Returns:
            子節點實體列表
        """
        pass
    
    @abstractmethod
    def find_children(self, node_id: int) -> List[LogicTreeNode]:
        """
        查詢節點的所有子節點
        
        Args:
            node_id: 節點 ID（整數）
            
        Returns:
            子節點實體列表
        """
        pass
    
    @abstractmethod
    def find_root_nodes(self, strategy_id: int) -> List[LogicTreeNode]:
        """
        查詢策略的所有根節點
        
        Args:
            strategy_id: 策略 ID（整數）
            
        Returns:
            根節點實體列表
        """
        pass
    
    @abstractmethod
    def delete(self, node_id: int) -> bool:
        """
        刪除邏輯樹節點
        
        Args:
            node_id: 節點 ID（整數）
            
        Returns:
            是否刪除成功
        """
        pass








