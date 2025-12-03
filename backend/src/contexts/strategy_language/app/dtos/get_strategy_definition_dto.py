"""
get_strategy_definition_dto.py - 取得策略定義 DTO
定義取得策略定義的輸入和輸出 DTO
"""

from pydantic import BaseModel, Field
from typing import List
from .create_strategy_definition_dto import (
    StrategyDTO,
    StrategyGroupDTO,
    LogicTreeNodeDTO,
)
from .manage_strategy_groups_and_conditions_dto import StrategyConditionDTO


class GetStrategyDefinitionInputDTO(BaseModel):
    """
    取得策略定義輸入 DTO
    
    包含：
    - strategy_id: 策略 ID
    """
    strategy_id: str = Field(..., description="策略 ID")
    
    class Config:
        json_schema_extra = {
            "example": {
                "strategy_id": "strategy-001"
            }
        }


class GetStrategyDefinitionOutputDTO(BaseModel):
    """
    取得策略定義輸出 DTO
    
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
                    "name": "Golden Cross Strategy",
                    "group_id": "group-001",
                    "root_logic_node_id": "node-001"
                },
                "groups": [
                    {
                        "id": "group-001",
                        "name": "趨勢追蹤策略",
                        "description": "基於趨勢的交易策略"
                    }
                ],
                "conditions": [],
                "logic_tree": []
            }
        }


