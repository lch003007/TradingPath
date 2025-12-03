"""
indicator_key.py - IndicatorKey 值物件
定義跨模組統一指標 Key 值物件
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class IndicatorKey:
    """
    IndicatorKey 值物件
    
    跨模組統一指標 Key
    封裝指標 Key 的不可變性和驗證邏輯
    """
    name: str
    
    def __post_init__(self):
        """
        驗證指標 Key 資料
        """
        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError("Indicator name must be a non-empty string")
        
        # 標準化指標名稱（去除首尾空白）
        object.__setattr__(self, 'name', self.name.strip())
    
    def is_empty(self) -> bool:
        """
        檢查指標 Key 是否為空
        
        Returns:
            是否為空
        """
        return not self.name or not self.name.strip()
    
    def __str__(self) -> str:
        """字串表示"""
        return f"IndicatorKey(name='{self.name}')"
    
    def __repr__(self) -> str:
        """詳細字串表示"""
        return f"IndicatorKey(name='{self.name}')"








