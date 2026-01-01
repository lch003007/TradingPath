"""
strategy_group_member_repository.py - 群組與策略關聯 Repository 介面
"""

from abc import ABC, abstractmethod
from typing import List

from src.contexts.strategy_language.domain.entities.strategy_group_member import StrategyGroupMember


class StrategyGroupMemberRepository(ABC):
    @abstractmethod
    def add_member(self, group_id: int, strategy_id: int) -> StrategyGroupMember:
        pass

    @abstractmethod
    def remove_member(self, group_id: int, strategy_id: int) -> bool:
        pass

    @abstractmethod
    def find_by_group(self, group_id: int) -> List[StrategyGroupMember]:
        pass

    @abstractmethod
    def find_by_strategy(self, strategy_id: int) -> List[StrategyGroupMember]:
        pass

