"""
condition_group_dto.py - ConditionGroup CRUD DTOs
"""

from pydantic import BaseModel, Field
from typing import Optional, List


class CreateConditionGroupInputDTO(BaseModel):
    name: str = Field(..., description="條件組名稱")
    conditions_logic: str = Field(
        ...,
        description="條件邏輯表達式，如 (1|2&3)|!4；僅允許數字、&、|、!、括號與空白，需為合法括號結構",
    )


class UpdateConditionGroupInputDTO(BaseModel):
    id: int = Field(..., gt=0)
    name: str = Field(..., description="條件組名稱")
    conditions_logic: str = Field(
        ...,
        description="條件邏輯表達式，如 (1|2&3)|!4；僅允許數字、&、|、!、括號與空白，需為合法括號結構",
    )


class ConditionGroupDTO(BaseModel):
    id: int
    name: str
    conditions_logic: str


class ListConditionGroupsOutputDTO(BaseModel):
    items: List[ConditionGroupDTO]


class DeleteConditionGroupOutputDTO(BaseModel):
    success: bool

