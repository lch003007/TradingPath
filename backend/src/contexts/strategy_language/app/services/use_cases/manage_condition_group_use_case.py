"""
manage_condition_group_use_case.py - ConditionGroup CRUD
"""

from typing import List
import re
from src.contexts.strategy_language.app.dtos.condition_group_dto import (
    CreateConditionGroupInputDTO,
    UpdateConditionGroupInputDTO,
    ConditionGroupDTO,
    ListConditionGroupsOutputDTO,
    DeleteConditionGroupOutputDTO,
)
from src.contexts.strategy_language.domain.repositories.condition_group_repository import ConditionGroupRepository
from src.contexts.strategy_language.domain.entities.condition_group import ConditionGroup
from src.shared.decorators import handle_app_errors


class ManageConditionGroupUseCase:
    def __init__(self, group_repository: ConditionGroupRepository):
        self.group_repository = group_repository

    def _validate_logic(self, logic: str) -> None:
        if not logic or not logic.strip():
            raise ValueError("conditions_logic cannot be empty")
        if not re.fullmatch(r"[0-9&|!\s()]+", logic):
            raise ValueError("conditions_logic only allows digits, &, |, !, parentheses, spaces")
        # 括號平衡檢查
        balance = 0
        for ch in logic:
            if ch == "(":
                balance += 1
            elif ch == ")":
                balance -= 1
            if balance < 0:
                raise ValueError("conditions_logic parentheses not balanced")
        if balance != 0:
            raise ValueError("conditions_logic parentheses not balanced")
        if not re.search(r"\d", logic):
            raise ValueError("conditions_logic must reference at least one condition id")

    @handle_app_errors
    def create(self, input_dto: CreateConditionGroupInputDTO) -> ConditionGroupDTO:
        self._validate_logic(input_dto.conditions_logic)
        entity = ConditionGroup.create(
            name=input_dto.name,
            conditions_logic=input_dto.conditions_logic,
        )
        saved = self.group_repository.save(entity)
        return ConditionGroupDTO(
            id=saved.id,
            name=saved.name,
            conditions_logic=saved.conditions_logic,
        )

    @handle_app_errors
    def update(self, input_dto: UpdateConditionGroupInputDTO) -> ConditionGroupDTO:
        self._validate_logic(input_dto.conditions_logic)
        entity = ConditionGroup.create(
            name=input_dto.name,
            conditions_logic=input_dto.conditions_logic,
            group_id=input_dto.id,
        )
        saved = self.group_repository.save(entity)
        return ConditionGroupDTO(
            id=saved.id,
            name=saved.name,
            conditions_logic=saved.conditions_logic,
        )

    @handle_app_errors
    def list_all(self) -> ListConditionGroupsOutputDTO:
        items: List[ConditionGroup] = self.group_repository.find_all()
        return ListConditionGroupsOutputDTO(
            items=[
                ConditionGroupDTO(id=g.id, name=g.name, conditions_logic=g.conditions_logic)
                for g in items
            ]
        )

    @handle_app_errors
    def delete(self, group_id: int) -> DeleteConditionGroupOutputDTO:
        ok = self.group_repository.soft_delete(group_id)
        return DeleteConditionGroupOutputDTO(success=ok)

