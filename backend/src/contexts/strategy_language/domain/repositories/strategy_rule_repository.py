"""
strategy_rule_repository.py - StrategyRule Repository 介面
"""

from abc import ABC, abstractmethod
from typing import List, Optional

from src.contexts.strategy_language.domain.entities.strategy_rule import StrategyRule


class StrategyRuleRepository(ABC):
    @abstractmethod
    def save(self, rule: StrategyRule) -> StrategyRule:
        pass

    @abstractmethod
    def find_by_id(self, rule_id: int) -> Optional[StrategyRule]:
        pass

    @abstractmethod
    def find_by_strategy(self, strategy_id: int) -> List[StrategyRule]:
        pass

    @abstractmethod
    def delete(self, rule_id: int) -> bool:
        pass

