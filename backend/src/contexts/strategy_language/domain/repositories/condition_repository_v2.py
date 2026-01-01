"""
condition_repository_v2.py - Condition Repository 介面（新模型）
"""

from abc import ABC, abstractmethod
from typing import List, Optional
from src.contexts.strategy_language.domain.entities.condition import Condition


class ConditionRepositoryV2(ABC):
    @abstractmethod
    def save(self, condition: Condition) -> Condition:
        pass

    @abstractmethod
    def find_by_id(self, condition_id: int) -> Optional[Condition]:
        pass

    @abstractmethod
    def find_all(self) -> List[Condition]:
        pass

    @abstractmethod
    def soft_delete(self, condition_id: int) -> bool:
        pass

