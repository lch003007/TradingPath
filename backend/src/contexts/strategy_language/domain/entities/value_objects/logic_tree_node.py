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
    
    邏輯樹節點，childrenIds 以 JSON array 儲存（存儲 Integer 列表）
    封裝邏輯樹節點的不可變性和驗證邏輯
    """
    id: int
    parent_id: Optional[int] = None
    children_ids: List[int] = field(default_factory=list)
    condition_id: Optional[int] = None
    aggregation: str = "AND"  # 子節點聚合方式：AND 或 OR
    
    def __post_init__(self):
        """
        驗證邏輯樹節點資料
        """
        if not isinstance(self.id, int) or self.id <= 0:
            raise ValueError("Node id must be a positive integer")
        
        if self.parent_id is not None:
            if not isinstance(self.parent_id, int) or self.parent_id <= 0:
                raise ValueError("Parent id must be a positive integer if provided")
        
        if not isinstance(self.children_ids, list):
            raise ValueError("Children ids must be a list")
        
        # 驗證所有 children_ids 都是正整數
        for child_id in self.children_ids:
            if not isinstance(child_id, int) or child_id <= 0:
                raise ValueError(f"Invalid child id in children_ids: {child_id}")
        
        if self.condition_id is not None:
            if not isinstance(self.condition_id, int) or self.condition_id <= 0:
                raise ValueError("Condition id must be a positive integer if provided")

        if self.aggregation is None:
            object.__setattr__(self, "aggregation", "AND")
        agg = self.aggregation.upper()
        if agg not in ("AND", "OR"):
            raise ValueError("Aggregation must be 'AND' or 'OR'")
        object.__setattr__(self, "aggregation", agg)
    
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
        return f"LogicTreeNode(id={self.id}, parent_id={self.parent_id}, children_count={len(self.children_ids)})"
    
    def __repr__(self) -> str:
        """詳細字串表示"""
        return (
            f"LogicTreeNode(id={self.id}, parent_id={self.parent_id}, "
            f"children_ids={self.children_ids}, condition_id={self.condition_id}, "
            f"aggregation='{self.aggregation}')"
        )








