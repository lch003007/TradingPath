"""
condition_group_repository.py - ConditionGroup Repository 介面（新模型）
"""

from abc import ABC, abstractmethod
from typing import List, Optional
from src.contexts.strategy_language.domain.entities.condition_group import ConditionGroup


class ConditionGroupRepository(ABC):
    @abstractmethod
    def save(self, group: ConditionGroup) -> ConditionGroup:
        pass

    @abstractmethod
    def find_by_id(self, group_id: int) -> Optional[ConditionGroup]:
        pass

    @abstractmethod
    def find_all(self) -> List[ConditionGroup]:
        pass

    @abstractmethod
    def soft_delete(self, group_id: int) -> bool:
        pass

