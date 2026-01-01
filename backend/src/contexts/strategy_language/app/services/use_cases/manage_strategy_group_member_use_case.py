"""
manage_strategy_group_member_use_case.py - StrategyGroupMember operations
"""

from typing import List
from src.contexts.strategy_language.app.dtos.strategy_group_dto import (
    AddStrategyToGroupInputDTO,
    RemoveStrategyFromGroupInputDTO,
    StrategyGroupMemberDTO,
    ListStrategyGroupMembersOutputDTO,
)
from src.contexts.strategy_language.domain.repositories.strategy_group_member_repository import (
    StrategyGroupMemberRepository,
)
from src.contexts.strategy_language.domain.repositories.strategy_group_repository import StrategyGroupRepository
from src.contexts.strategy_language.domain.repositories.strategy_repository import StrategyRepository
from src.shared.decorators import handle_app_errors


class ManageStrategyGroupMemberUseCase:
    def __init__(
        self,
        member_repository: StrategyGroupMemberRepository,
        group_repository: StrategyGroupRepository,
        strategy_repository: StrategyRepository,
    ):
        self.member_repository = member_repository
        self.group_repository = group_repository
        self.strategy_repository = strategy_repository

    def _ensure_exists(self, group_id: int, strategy_id: int) -> None:
        if not self.group_repository.find_by_id(group_id):
            raise ValueError(f"Group {group_id} not found")
        if not self.strategy_repository.find_by_id(strategy_id):
            raise ValueError(f"Strategy {strategy_id} not found")

    @handle_app_errors
    def add(self, input_dto: AddStrategyToGroupInputDTO) -> StrategyGroupMemberDTO:
        self._ensure_exists(input_dto.group_id, input_dto.strategy_id)
        entity = self.member_repository.add_member(input_dto.group_id, input_dto.strategy_id)
        return StrategyGroupMemberDTO(group_id=entity.group_id, strategy_id=entity.strategy_id)

    @handle_app_errors
    def remove(self, input_dto: RemoveStrategyFromGroupInputDTO) -> StrategyGroupMemberDTO:
        self._ensure_exists(input_dto.group_id, input_dto.strategy_id)
        self.member_repository.remove_member(input_dto.group_id, input_dto.strategy_id)
        return StrategyGroupMemberDTO(group_id=input_dto.group_id, strategy_id=input_dto.strategy_id)

    @handle_app_errors
    def list_by_group(self, group_id: int) -> ListStrategyGroupMembersOutputDTO:
        members = self.member_repository.find_by_group(group_id)
        return ListStrategyGroupMembersOutputDTO(
            items=[StrategyGroupMemberDTO(group_id=m.group_id, strategy_id=m.strategy_id) for m in members]
        )

    @handle_app_errors
    def list_by_strategy(self, strategy_id: int) -> ListStrategyGroupMembersOutputDTO:
        members = self.member_repository.find_by_strategy(strategy_id)
        return ListStrategyGroupMembersOutputDTO(
            items=[StrategyGroupMemberDTO(group_id=m.group_id, strategy_id=m.strategy_id) for m in members]
        )

