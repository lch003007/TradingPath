"""
strategy_group_dto.py - StrategyGroup DTOs
"""

from typing import List, Optional
from pydantic import BaseModel, Field


class CreateStrategyGroupInputDTO(BaseModel):
    name: str = Field(..., description="策略群組名稱")
    description: Optional[str] = Field(None, description="描述（可選）")


class UpdateStrategyGroupInputDTO(BaseModel):
    id: int = Field(..., gt=0)
    name: str = Field(..., description="策略群組名稱")
    description: Optional[str] = Field(None, description="描述（可選）")


class StrategyGroupDTO(BaseModel):
    id: int
    name: str
    description: Optional[str] = None


class ListStrategyGroupsOutputDTO(BaseModel):
    items: List[StrategyGroupDTO]


class DeleteStrategyGroupOutputDTO(BaseModel):
    success: bool


class AddStrategyToGroupInputDTO(BaseModel):
    group_id: int = Field(..., gt=0)
    strategy_id: int = Field(..., gt=0)


class RemoveStrategyFromGroupInputDTO(BaseModel):
    group_id: int = Field(..., gt=0)
    strategy_id: int = Field(..., gt=0)


class StrategyGroupMemberDTO(BaseModel):
    group_id: int
    strategy_id: int


class ListStrategyGroupMembersOutputDTO(BaseModel):
    items: List[StrategyGroupMemberDTO]

