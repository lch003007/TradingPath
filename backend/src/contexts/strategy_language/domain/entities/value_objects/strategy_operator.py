"""
strategy_operator.py - StrategyOperator 值物件
定義策略運算子值物件
"""

from dataclasses import dataclass
from enum import Enum


class OperatorCode(Enum):
    """運算子代碼枚舉"""
    # 比較運算子
    GT = "GT"  # 大於 >
    GTE = "GTE"  # 大於等於 >=
    LT = "LT"  # 小於 <
    LTE = "LTE"  # 小於等於 <=
    EQ = "EQ"  # 等於 ==
    NEQ = "NEQ"  # 不等於 !=
    
    # 邏輯運算子
    AND = "AND"  # 邏輯與
    OR = "OR"  # 邏輯或
    NOT = "NOT"  # 邏輯非


@dataclass(frozen=True)
class StrategyOperator:
    """
    StrategyOperator 值物件
    
    受控策略運算子，例如 >、<、==、AND、OR
    封裝運算子的不可變性和驗證邏輯
    """
    code: str
    symbol: str
    description: str
    
    def __post_init__(self):
        """
        驗證運算子資料
        """
        if not isinstance(self.code, str) or not self.code.strip():
            raise ValueError("Operator code must be a non-empty string")
        
        if not isinstance(self.symbol, str) or not self.symbol.strip():
            raise ValueError("Operator symbol must be a non-empty string")
        
        if not isinstance(self.description, str):
            raise ValueError("Operator description must be a string")
        
        # 標準化代碼為大寫
        object.__setattr__(self, 'code', self.code.strip().upper())
        object.__setattr__(self, 'symbol', self.symbol.strip())
        object.__setattr__(self, 'description', self.description.strip())
        
        # 驗證代碼是否為有效的運算子代碼
        valid_codes = [op.value for op in OperatorCode]
        if self.code not in valid_codes:
            raise ValueError(f"Invalid operator code: {self.code}. Valid codes are: {valid_codes}")
    
    def is_comparison_operator(self) -> bool:
        """
        檢查是否為比較運算子
        
        Returns:
            是否為比較運算子（GT, GTE, LT, LTE, EQ, NEQ）
        """
        comparison_codes = ["GT", "GTE", "LT", "LTE", "EQ", "NEQ"]
        return self.code in comparison_codes
    
    def is_logical_operator(self) -> bool:
        """
        檢查是否為邏輯運算子
        
        Returns:
            是否為邏輯運算子（AND, OR, NOT）
        """
        logical_codes = ["AND", "OR", "NOT"]
        return self.code in logical_codes
    
    def __str__(self) -> str:
        """字串表示"""
        return f"StrategyOperator(code='{self.code}', symbol='{self.symbol}')"
    
    def __repr__(self) -> str:
        """詳細字串表示"""
        return (
            f"StrategyOperator(code='{self.code}', symbol='{self.symbol}', "
            f"description='{self.description}')"
        )








