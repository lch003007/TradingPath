"""
logic_tree_node.py - LogicTreeNode 值物件
定義邏輯樹節點值物件
"""

from dataclasses import dataclass, field
from typing import List, Optional


@dataclass(frozen=True)
class LogicTreeNode:
    """
    LogicTreeNode 值物件
    
    邏輯樹節點，childrenIds 以 JSON array 儲存
    封裝邏輯樹節點的不可變性和驗證邏輯
    """
    id: str
    parent_id: Optional[str] = None
    children_ids: List[str] = field(default_factory=list)
    condition_id: Optional[str] = None
    
    def __post_init__(self):
        """
        驗證邏輯樹節點資料
        """
        if not isinstance(self.id, str) or not self.id.strip():
            raise ValueError("Node id must be a non-empty string")
        
        if self.parent_id is not None:
            if not isinstance(self.parent_id, str) or not self.parent_id.strip():
                raise ValueError("Parent id must be a non-empty string if provided")
        
        if not isinstance(self.children_ids, list):
            raise ValueError("Children ids must be a list")
        
        # 驗證所有 children_ids 都是字串
        for child_id in self.children_ids:
            if not isinstance(child_id, str) or not child_id.strip():
                raise ValueError(f"Invalid child id in children_ids: {child_id}")
        
        if self.condition_id is not None:
            if not isinstance(self.condition_id, str) or not self.condition_id.strip():
                raise ValueError("Condition id must be a non-empty string if provided")
        
        # 標準化 ID（去除首尾空白）
        object.__setattr__(self, 'id', self.id.strip())
        if self.parent_id:
            object.__setattr__(self, 'parent_id', self.parent_id.strip())
        if self.condition_id:
            object.__setattr__(self, 'condition_id', self.condition_id.strip())
        
        # 標準化 children_ids
        normalized_children = [child_id.strip() for child_id in self.children_ids if child_id.strip()]
        object.__setattr__(self, 'children_ids', normalized_children)
    
    def is_root(self) -> bool:
        """
        檢查是否為根節點（沒有父節點）
        
        Returns:
            是否為根節點
        """
        return self.parent_id is None
    
    def is_leaf(self) -> bool:
        """
        檢查是否為葉節點（沒有子節點）
        
        Returns:
            是否為葉節點
        """
        return len(self.children_ids) == 0
    
    def has_children(self) -> bool:
        """
        檢查是否有子節點
        
        Returns:
            是否有子節點
        """
        return len(self.children_ids) > 0
    
    def get_children_count(self) -> int:
        """
        取得子節點數量
        
        Returns:
            子節點數量
        """
        return len(self.children_ids)
    
    def has_condition(self) -> bool:
        """
        檢查是否有關聯的條件
        
        Returns:
            是否有條件
        """
        return self.condition_id is not None
    
    def __str__(self) -> str:
        """字串表示"""
        return f"LogicTreeNode(id='{self.id}', parent_id={self.parent_id}, children_count={len(self.children_ids)})"
    
    def __repr__(self) -> str:
        """詳細字串表示"""
        return (
            f"LogicTreeNode(id='{self.id}', parent_id={self.parent_id}, "
            f"children_ids={self.children_ids}, condition_id={self.condition_id})"
        )








