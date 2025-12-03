"""
derived_field.py - DerivedField 實體
定義衍生欄位領域實體和業務邏輯
"""

from dataclasses import dataclass
from datetime import datetime


@dataclass
class DerivedField:
    """
    DerivedField 領域實體
    
    從原始 K 線或其他欄位運算出的衍生欄位，例如 price_change_ratio
    封裝衍生欄位的業務邏輯和驗證
    """
    id: int
    name: str
    expression: str
    value: float
    computed_at: datetime
    
    @staticmethod
    def create(
        name: str,
        expression: str,
        value: float,
        computed_at: datetime
    ) -> "DerivedField":
        """
        建立新的衍生欄位實體
        
        Args:
            name: 欄位名稱（例如 "price_change_ratio", "volume_ma_ratio"）
            expression: 計算表達式（例如 "close / open - 1"）
            value: 計算結果值
            computed_at: 計算時間
            
        Returns:
            新的 DerivedField 實體
            
        Raises:
            ValueError: 欄位資料不合法
        """
        # 驗證欄位名稱
        if not name or not name.strip():
            raise ValueError("Field name cannot be empty")
        
        # 驗證表達式
        if not expression or not expression.strip():
            raise ValueError("Expression cannot be empty")
        
        # 驗證計算值
        if not isinstance(value, (int, float)):
            raise ValueError("Field value must be numeric")
        
        # 驗證計算時間
        if computed_at is None:
            raise ValueError("Computed at time cannot be None")
        
        return DerivedField(
            id=0,  # 新實體，ID 由資料庫生成
            name=name.strip(),
            expression=expression.strip(),
            value=float(value),
            computed_at=computed_at
        )
    
    def validate_expression_format(self) -> bool:
        """
        驗證表達式格式是否基本合法
        
        Returns:
            是否格式合法
        """
        if not self.expression or not self.expression.strip():
            return False
        
        # 基本檢查：表達式不應為空
        # 實際的表達式解析和驗證應在 Domain Service 中進行
        return True
    
    def is_valid(self) -> bool:
        """
        檢查衍生欄位是否有效
        
        Returns:
            是否有效
        """
        return (
            self.name is not None and self.name.strip() != "" and
            self.expression is not None and self.expression.strip() != "" and
            isinstance(self.value, (int, float)) and
            self.computed_at is not None
        )
    
    def __str__(self) -> str:
        """字串表示"""
        return f"DerivedField(name={self.name}, value={self.value}, computed_at={self.computed_at})"
    
    def __repr__(self) -> str:
        """詳細字串表示"""
        return (
            f"DerivedField(id={self.id}, name='{self.name}', "
            f"expression='{self.expression}', value={self.value}, "
            f"computed_at={self.computed_at})"
        )




