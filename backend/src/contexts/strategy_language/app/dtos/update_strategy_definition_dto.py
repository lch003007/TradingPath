"""
update_strategy_definition_dto.py - 更新策略定義 DTO
定義更新策略定義的輸入和輸出 DTO
"""

from pydantic import BaseModel, Field
from typing import List
from .create_strategy_definition_dto import (
    StrategyDTO,
    StrategyGroupDTO,
    LogicTreeNodeDTO,
)
from .manage_strategy_groups_and_conditions_dto import StrategyConditionDTO


class UpdateStrategyDefinitionInputDTO(BaseModel):
    """
    更新策略定義輸入 DTO
    
    包含：
    - strategy: 策略
    - groups: 策略群組列表
    - conditions: 條件列表
    - logic_tree: 邏輯樹節點列表
    """
    strategy: StrategyDTO = Field(..., description="策略")
    groups: List[StrategyGroupDTO] = Field(default_factory=list, description="策略群組列表")
    conditions: List[StrategyConditionDTO] = Field(default_factory=list, description="條件列表")
    logic_tree: List[LogicTreeNodeDTO] = Field(default_factory=list, description="邏輯樹節點列表")
    
    class Config:
        json_schema_extra = {
            "example": {
                "strategy": {
                    "id": "strategy-001",
                    "name": "Updated Golden Cross Strategy",
                    "group_id": "group-001"
                },
                "groups": [],
                "conditions": [],
                "logic_tree": []
            }
        }


class UpdateStrategyDefinitionOutputDTO(BaseModel):
    """
    更新策略定義輸出 DTO
    
    包含：
    - strategy_id: 策略 ID
    - success: 是否成功
    """
    strategy_id: str = Field(..., description="策略 ID")
    success: bool = Field(..., description="是否成功")
    
    class Config:
        json_schema_extra = {
            "example": {
                "strategy_id": "strategy-001",
                "success": True
            }
        }


