"""
manage_strategy_group_use_case.py - StrategyGroup CRUD
"""

from typing import List
from src.contexts.strategy_language.app.dtos.strategy_group_dto import (
    CreateStrategyGroupInputDTO,
    UpdateStrategyGroupInputDTO,
    StrategyGroupDTO,
    ListStrategyGroupsOutputDTO,
    DeleteStrategyGroupOutputDTO,
)
from src.contexts.strategy_language.domain.repositories.strategy_group_repository import StrategyGroupRepository
from src.contexts.strategy_language.domain.entities.strategy_group import StrategyGroup
from src.shared.decorators import handle_app_errors


class ManageStrategyGroupUseCase:
    def __init__(self, group_repository: StrategyGroupRepository):
        self.group_repository = group_repository

    @handle_app_errors
    def create(self, input_dto: CreateStrategyGroupInputDTO) -> StrategyGroupDTO:
        entity = StrategyGroup.create(
            name=input_dto.name,
            description=input_dto.description,
        )
        saved = self.group_repository.save(entity)
        return StrategyGroupDTO(id=saved.id, name=saved.name, description=saved.description)

    @handle_app_errors
    def update(self, input_dto: UpdateStrategyGroupInputDTO) -> StrategyGroupDTO:
        entity = StrategyGroup.create(
            name=input_dto.name,
            description=input_dto.description,
            group_id=input_dto.id,
        )
        saved = self.group_repository.save(entity)
        return StrategyGroupDTO(id=saved.id, name=saved.name, description=saved.description)

    @handle_app_errors
    def list_all(self) -> ListStrategyGroupsOutputDTO:
        items: List[StrategyGroup] = self.group_repository.find_all()
        return ListStrategyGroupsOutputDTO(
            items=[StrategyGroupDTO(id=g.id, name=g.name, description=g.description) for g in items]
        )

    @handle_app_errors
    def delete(self, group_id: int) -> DeleteStrategyGroupOutputDTO:
        ok = self.group_repository.delete(group_id)
        return DeleteStrategyGroupOutputDTO(success=ok)

