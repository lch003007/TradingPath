"""
strategy_group_member.py - 群組與策略的關聯實體
"""

from dataclasses import dataclass


@dataclass
class StrategyGroupMember:
    group_id: int
    strategy_id: int

    @staticmethod
    def create(group_id: int, strategy_id: int) -> "StrategyGroupMember":
        if group_id is None or group_id <= 0:
            raise ValueError("Group id must be a positive integer")
        if strategy_id is None or strategy_id <= 0:
            raise ValueError("Strategy id must be a positive integer")
        return StrategyGroupMember(group_id=group_id, strategy_id=strategy_id)

