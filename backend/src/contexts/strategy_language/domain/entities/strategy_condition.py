"""
strategy_condition.py - StrategyCondition 實體
定義策略條件領域實體和業務邏輯
"""

from dataclasses import dataclass
from typing import Optional

from .value_objects.strategy_operator import StrategyOperator
from .value_objects.strategy_operand import StrategyOperand


@dataclass
class StrategyCondition:
    """
    StrategyCondition 領域實體
    
    策略條件，包含左右 Operand 與運算子
    封裝策略條件的業務邏輯和驗證
    """
    id: int
    strategy_id: int
    operator: StrategyOperator
    left_operand: StrategyOperand
    right_operand: StrategyOperand
    logic_node_id: int
    
    @staticmethod
    def create(
        strategy_id: int,
        operator: StrategyOperator,
        left_operand: StrategyOperand,
        right_operand: StrategyOperand,
        logic_node_id: int,
        condition_id: Optional[int] = None
    ) -> "StrategyCondition":
        """
        建立新的策略條件實體
        
        Args:
            strategy_id: 策略 ID（整數）
            operator: 運算子
            left_operand: 左運算元
            right_operand: 右運算元
            logic_node_id: 邏輯節點 ID（整數）
            condition_id: 條件 ID（可選，如果不提供則由資料庫自動生成）
            
        Returns:
            新的 StrategyCondition 實體
            
        Raises:
            ValueError: 條件資料不合法
        """
        # 驗證策略 ID
        if strategy_id is None or strategy_id <= 0:
            raise ValueError("Strategy id must be a positive integer")
        
        # 驗證運算子
        if not isinstance(operator, StrategyOperator):
            raise ValueError("Operator must be a StrategyOperator instance")
        
        # 驗證運算元
        if not isinstance(left_operand, StrategyOperand):
            raise ValueError("Left operand must be a StrategyOperand instance")
        
        if not isinstance(right_operand, StrategyOperand):
            raise ValueError("Right operand must be a StrategyOperand instance")
        
        # 驗證邏輯節點 ID
        if logic_node_id is None or logic_node_id <= 0:
            raise ValueError("Logic node id must be a positive integer")
        
        # 驗證運算子類型（比較運算子需要兩個運算元）
        if operator.is_comparison_operator():
            # 比較運算子必須有左右運算元
            pass  # 已經有左右運算元，無需額外驗證
        elif operator.is_logical_operator():
            # 邏輯運算子（AND, OR）也需要兩個運算元
            # NOT 運算子可能需要特殊處理，這裡簡化為也需要兩個運算元
            pass
        
        # 驗證 condition_id（如果提供）
        if condition_id is not None and condition_id <= 0:
            raise ValueError("Condition id must be a positive integer if provided")
        
        # 如果未提供 condition_id，則設為 0（讓資料庫自動生成）
        if condition_id is None:
            condition_id = 0
        
        return StrategyCondition(
            id=condition_id,
            strategy_id=strategy_id,
            operator=operator,
            left_operand=left_operand,
            right_operand=right_operand,
            logic_node_id=logic_node_id
        )
    
    def update_operator(self, new_operator: StrategyOperator) -> None:
        """
        更新運算子
        
        Args:
            new_operator: 新的運算子
            
        Raises:
            ValueError: 運算子不合法
        """
        if not isinstance(new_operator, StrategyOperator):
            raise ValueError("Operator must be a StrategyOperator instance")
        
        self.operator = new_operator
    
    def update_left_operand(self, new_operand: StrategyOperand) -> None:
        """
        更新左運算元
        
        Args:
            new_operand: 新的左運算元
            
        Raises:
            ValueError: 運算元不合法
        """
        if not isinstance(new_operand, StrategyOperand):
            raise ValueError("Left operand must be a StrategyOperand instance")
        
        self.left_operand = new_operand
    
    def update_right_operand(self, new_operand: StrategyOperand) -> None:
        """
        更新右運算元
        
        Args:
            new_operand: 新的右運算元
            
        Raises:
            ValueError: 運算元不合法
        """
        if not isinstance(new_operand, StrategyOperand):
            raise ValueError("Right operand must be a StrategyOperand instance")
        
        self.right_operand = new_operand
    
    def validate(self) -> bool:
        """
        驗證條件完整性
        
        Returns:
            條件是否完整有效
        """
        return (
            self.id is not None and self.id > 0 and
            self.strategy_id is not None and self.strategy_id > 0 and
            self.operator is not None and
            self.left_operand is not None and
            self.right_operand is not None and
            self.logic_node_id is not None and self.logic_node_id > 0
        )
    
    def __str__(self) -> str:
        """字串表示"""
        return (
            f"StrategyCondition(id={self.id}, strategy_id={self.strategy_id}, "
            f"operator={self.operator.code})"
        )
    
    def __repr__(self) -> str:
        """詳細字串表示"""
        return (
            f"StrategyCondition(id={self.id}, strategy_id={self.strategy_id}, "
            f"operator={self.operator}, left_operand={self.left_operand}, "
            f"right_operand={self.right_operand}, logic_node_id={self.logic_node_id})"
        )








