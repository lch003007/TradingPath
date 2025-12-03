"""
quick_selection_criteria.py - QuickSelectionCriteria 值物件
定義快速選股條件
"""

from dataclasses import dataclass
from typing import Dict, Any, Optional


@dataclass(frozen=True)
class QuickSelectionCriteria:
    """
    QuickSelectionCriteria 值物件
    
    快速選股條件，用於定義快速選股的篩選規則
    值物件是不可變的，一旦建立就不能修改
    
    責任：
    - 封裝快速選股的篩選條件
    - 驗證篩選條件的合法性
    - 提供條件查詢方法
    
    使用場景：
    - 快速選股時定義篩選條件
    - 傳遞選股條件給選股服務
    """
    filters: Dict[str, Any]
    
    @staticmethod
    def create(filters: Dict[str, Any]) -> "QuickSelectionCriteria":
        """
        建立新的快速選股條件值物件
        
        Args:
            filters: 篩選條件字典，例如：
                {
                    "min_price": 10.0,
                    "max_price": 100.0,
                    "min_volume": 1000000,
                    "sector": "Technology"
                }
            
        Returns:
            新的 QuickSelectionCriteria 值物件
            
        Raises:
            ValueError: 篩選條件不合法
        """
        if filters is None:
            raise ValueError("Filters cannot be None")
        
        if not isinstance(filters, dict):
            raise ValueError("Filters must be a dictionary")
        
        # 驗證 filters 不為空（至少需要一個篩選條件）
        if len(filters) == 0:
            raise ValueError("Filters cannot be empty")
        
        # 建立不可變的字典副本
        frozen_filters = dict(filters)
        
        return QuickSelectionCriteria(filters=frozen_filters)
    
    def get_filter(self, key: str, default: Any = None) -> Any:
        """
        取得指定的篩選條件值
        
        Args:
            key: 篩選條件鍵
            default: 預設值（如果鍵不存在）
            
        Returns:
            篩選條件值
        """
        return self.filters.get(key, default)
    
    def has_filter(self, key: str) -> bool:
        """
        檢查是否包含指定的篩選條件
        
        Args:
            key: 篩選條件鍵
            
        Returns:
            是否包含該篩選條件
        """
        return key in self.filters
    
    def get_all_filters(self) -> Dict[str, Any]:
        """
        取得所有篩選條件
        
        Returns:
            所有篩選條件的字典副本
        """
        return dict(self.filters)
    
    def is_empty(self) -> bool:
        """
        檢查篩選條件是否為空
        
        Returns:
            是否為空
        """
        return len(self.filters) == 0


