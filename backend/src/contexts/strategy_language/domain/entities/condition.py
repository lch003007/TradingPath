"""
condition.py - Condition 實體（新策略模型）
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class Condition:
    id: int
    name: str
    left_expression: str
    operator: str  # GT/GTE/LT/LTE/EQ
    right_expression: str
    deleted_at: Optional[str] = None  # ISO string or None

    @staticmethod
    def create(
        name: str,
        left_expression: str,
        operator: str,
        right_expression: str,
        condition_id: Optional[int] = None,
        deleted_at: Optional[str] = None,
    ) -> "Condition":
        if not name or not name.strip():
            raise ValueError("Condition name cannot be empty")
        if not left_expression or not left_expression.strip():
            raise ValueError("Left expression cannot be empty")
        if not right_expression or not right_expression.strip():
            raise ValueError("Right expression cannot be empty")
        op = operator.strip().upper()
        if op not in ("GT", "GTE", "LT", "LTE", "EQ"):
            raise ValueError("Operator must be one of GT/GTE/LT/LTE/EQ")
        if condition_id is None or condition_id <= 0:
            condition_id = 0
        return Condition(
            id=condition_id,
            name=name.strip(),
            left_expression=left_expression.strip(),
            operator=op,
            right_expression=right_expression.strip(),
            deleted_at=deleted_at,
        )

