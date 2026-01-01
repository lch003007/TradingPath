"""
condition_group.py - ConditionGroup 實體
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class ConditionGroup:
    id: int
    name: str
    conditions_logic: str  # e.g. "(1|2&3)|!4"
    deleted_at: Optional[str] = None

    @staticmethod
    def create(
        name: str,
        conditions_logic: str,
        group_id: Optional[int] = None,
        deleted_at: Optional[str] = None,
    ) -> "ConditionGroup":
        if not name or not name.strip():
            raise ValueError("ConditionGroup name cannot be empty")
        if not conditions_logic or not conditions_logic.strip():
            raise ValueError("conditions_logic cannot be empty")
        if group_id is None or group_id <= 0:
            group_id = 0
        return ConditionGroup(
            id=group_id,
            name=name.strip(),
            conditions_logic=conditions_logic.strip(),
            deleted_at=deleted_at,
        )

