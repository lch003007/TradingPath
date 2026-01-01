"""
manage_strategy_v2_use_case.py - 新版 Strategy CRUD（買/賣條件組）
"""

from typing import List
from src.contexts.strategy_language.domain.repositories.strategy_repository import StrategyRepository
from src.contexts.strategy_language.domain.entities.strategy import Strategy
from src.contexts.strategy_language.app.dtos.strategy_v2_dto import (
    CreateStrategyInputDTO,
    UpdateStrategyInputDTO,
    StrategyDTO,
    ListStrategiesOutputDTO,
    DeleteStrategyOutputDTO,
)
from src.shared.decorators import handle_app_errors


class ManageStrategyV2UseCase:
    def __init__(self, strategy_repository: StrategyRepository):
        self.strategy_repository = strategy_repository

    @handle_app_errors
    def create(self, input_dto: CreateStrategyInputDTO) -> StrategyDTO:
        entity = Strategy.create(
            name=input_dto.name,
            buy_condition_group_id=input_dto.buy_condition_group_id or 0,
            sell_condition_group_id=input_dto.sell_condition_group_id or 0,
        )
        saved = self.strategy_repository.save(entity)
        return StrategyDTO(
            id=saved.id,
            name=saved.name,
            buy_condition_group_id=saved.buy_condition_group_id,
            sell_condition_group_id=saved.sell_condition_group_id,
        )

    @handle_app_errors
    def update(self, input_dto: UpdateStrategyInputDTO) -> StrategyDTO:
        entity = Strategy.create(
            name=input_dto.name,
            buy_condition_group_id=input_dto.buy_condition_group_id or 0,
            sell_condition_group_id=input_dto.sell_condition_group_id or 0,
            strategy_id=input_dto.id,
        )
        saved = self.strategy_repository.save(entity)
        return StrategyDTO(
            id=saved.id,
            name=saved.name,
            buy_condition_group_id=saved.buy_condition_group_id,
            sell_condition_group_id=saved.sell_condition_group_id,
        )

    @handle_app_errors
    def list_all(self) -> ListStrategiesOutputDTO:
        items: List[Strategy] = self.strategy_repository.find_all()
        return ListStrategiesOutputDTO(
            items=[
                StrategyDTO(
                    id=s.id,
                    name=s.name,
                    buy_condition_group_id=s.buy_condition_group_id,
                    sell_condition_group_id=s.sell_condition_group_id,
                )
                for s in items
            ]
        )

    @handle_app_errors
    def delete(self, strategy_id: int) -> DeleteStrategyOutputDTO:
        ok = self.strategy_repository.soft_delete(strategy_id)
        return DeleteStrategyOutputDTO(success=ok)

