"""
strategy_operand.py - StrategyOperand 值物件
定義策略運算元值物件
"""

from dataclasses import dataclass
from enum import Enum


class OperandType(Enum):
    """運算元類型枚舉"""
    CONSTANT = "CONSTANT"  # 常數值
    INDICATOR = "INDICATOR"  # 指標
    FIELD = "FIELD"  # 欄位


@dataclass(frozen=True)
class StrategyOperand:
    """
    StrategyOperand 值物件
    
    Operand 類型以 enum 固定（CONSTANT, INDICATOR, FIELD）
    封裝運算元的不可變性和驗證邏輯
    """
    type: OperandType
    value: str
    
    def __post_init__(self):
        """
        驗證運算元資料
        """
        if not isinstance(self.type, OperandType):
            raise ValueError(f"Operand type must be an OperandType enum, got {type(self.type)}")
        
        if not isinstance(self.value, str):
            raise ValueError("Operand value must be a string")
        
        # 驗證 value 不能為空（除非有特殊需求）
        if not self.value.strip():
            raise ValueError("Operand value cannot be empty")
        
        # 標準化 value（去除首尾空白）
        object.__setattr__(self, 'value', self.value.strip())
    
    def is_constant(self) -> bool:
        """
        檢查是否為常數類型
        
        Returns:
            是否為常數類型
        """
        return self.type == OperandType.CONSTANT
    
    def is_indicator(self) -> bool:
        """
        檢查是否為指標類型
        
        Returns:
            是否為指標類型
        """
        return self.type == OperandType.INDICATOR
    
    def is_field(self) -> bool:
        """
        檢查是否為欄位類型
        
        Returns:
            是否為欄位類型
        """
        return self.type == OperandType.FIELD
    
    def get_numeric_value(self) -> float:
        """
        取得數值（僅適用於 CONSTANT 類型）
        
        Returns:
            數值
        
        Raises:
            ValueError: 如果不是 CONSTANT 類型或無法轉換為數值
        """
        if not self.is_constant():
            raise ValueError(f"Cannot get numeric value for non-constant operand type: {self.type}")
        
        try:
            return float(self.value)
        except ValueError:
            raise ValueError(f"Cannot convert operand value '{self.value}' to numeric")
    
    def __str__(self) -> str:
        """字串表示"""
        return f"StrategyOperand(type={self.type.value}, value='{self.value}')"
    
    def __repr__(self) -> str:
        """詳細字串表示"""
        return f"StrategyOperand(type={self.type.value}, value='{self.value}')"








