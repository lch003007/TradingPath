"""
create_strategy_definition_dto.py - 建立策略定義 DTO
定義建立策略定義的輸入和輸出 DTO
"""

from pydantic import BaseModel, Field
from typing import List, Optional
from .create_strategy_logic_tree_dto import LogicTreeNodeDTO
from .manage_strategy_groups_and_conditions_dto import StrategyConditionDTO


class StrategyDTO(BaseModel):
    """
    策略 DTO
    用於 DTO 傳輸的策略結構
    """
    id: Optional[int] = Field(default=0, description="策略 ID（可選，如果不提供則由資料庫自動生成）")
    name: str = Field(..., description="策略名稱")
    group_id: int = Field(..., description="群組 ID")
    root_logic_node_id: Optional[int] = Field(None, description="根邏輯節點 ID")


class StrategyGroupDTO(BaseModel):
    """
    策略群組 DTO
    用於 DTO 傳輸的策略群組結構
    """
    id: Optional[int] = Field(default=0, description="群組 ID（可選，如果不提供則由資料庫自動生成）")
    name: str = Field(..., description="群組名稱")
    description: Optional[str] = Field(None, description="群組描述")


class CreateStrategyDefinitionInputDTO(BaseModel):
    """
    建立策略定義輸入 DTO
    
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
                    "name": "空殼策略（可搭配 strategy-rules）",
                    "group_id": 1
                },
                "groups": [
                    {
                        "name": "技術策略群組",
                        "description": "可選，若已有群組可省略並直接填 group_id"
                    }
                ],
                "conditions": [],
                "logic_tree": []
            }
        }


class CreateStrategyDefinitionOutputDTO(BaseModel):
    """
    建立策略定義輸出 DTO
    
    包含：
    - strategy_id: 策略 ID
    - success: 是否成功
    """
    strategy_id: int = Field(..., description="策略 ID")
    success: bool = Field(..., description="是否成功")
    
    class Config:
        json_schema_extra = {
            "example": {
                "strategy_id": 1,
                "success": True
            }
        }


