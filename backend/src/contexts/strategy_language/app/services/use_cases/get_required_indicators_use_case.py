"""
get_required_indicators_use_case.py - 解析策略所需指標
"""

import re
from typing import Set, List
from src.contexts.strategy_language.domain.repositories.strategy_repository import StrategyRepository
from src.contexts.strategy_language.domain.repositories.condition_group_repository import ConditionGroupRepository
from src.contexts.strategy_language.domain.repositories.condition_repository_v2 import ConditionRepositoryV2
from src.contexts.strategy_language.app.dtos.strategy_v2_dto import (
    GetRequiredIndicatorsInputDTO,
    GetRequiredIndicatorsOutputDTO,
)
from src.shared.decorators import handle_app_errors
from src.core.logger.logger import logger


class GetRequiredIndicatorsUseCase:
    def __init__(
        self,
        strategy_repository: StrategyRepository,
        condition_group_repository: ConditionGroupRepository,
        condition_repository: ConditionRepositoryV2,
    ):
        self.strategy_repository = strategy_repository
        self.condition_group_repository = condition_group_repository
        self.condition_repository = condition_repository

    @handle_app_errors
    def execute(self, input_dto: GetRequiredIndicatorsInputDTO) -> GetRequiredIndicatorsOutputDTO:
        strategy = self.strategy_repository.find_by_id(input_dto.strategy_id)
        if not strategy:
            raise ValueError(f"Strategy {input_dto.strategy_id} not found")

        indicator_set: Set[str] = set()
        bar_fields: Set[str] = set()
        trade_fields: Set[str] = set()

        def collect_from_expression(expr: str):
            if not expr:
                return
            for m in re.findall(r"ind\.([A-Za-z0-9\._]+)", expr):
                indicator_set.add(m)
            for m in re.findall(r"bar\.(open|high|low|close|volume)", expr):
                bar_fields.add(m)
            if re.search(r"trade\.(last_trade_price|lastTradePrice)", expr):
                trade_fields.add("last_trade_price")
            if re.search(r"trade\.position_size", expr):
                trade_fields.add("position_size")

        def process_condition_group(group_id: int):
            if not group_id:
                return
            group = self.condition_group_repository.find_by_id(group_id)
            if not group:
                return
            # extract condition ids from logic
            ids = re.findall(r"(\d+)", group.conditions_logic)
            for cid_str in ids:
                cid = int(cid_str)
                cond = self.condition_repository.find_by_id(cid)
                if cond:
                    collect_from_expression(cond.left_expression)
                    collect_from_expression(cond.right_expression)

        process_condition_group(strategy.buy_condition_group_id)
        process_condition_group(strategy.sell_condition_group_id)

        return GetRequiredIndicatorsOutputDTO(
            indicators=sorted(indicator_set),
            bar_fields=sorted(bar_fields),
            trade_fields=sorted(trade_fields),
        )

