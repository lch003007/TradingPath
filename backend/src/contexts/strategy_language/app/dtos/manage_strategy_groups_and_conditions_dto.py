"""
manage_strategy_groups_and_conditions_dto.py - 管理策略群組與條件 DTO
定義管理策略群組與條件的輸入和輸出 DTO
"""

from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional


class StrategyConditionDTO(BaseModel):
    """
    策略條件 DTO
    用於 DTO 傳輸的策略條件結構
    """
    id: Optional[str] = Field(None, description="條件 ID")
    strategy_id: str = Field(..., description="策略 ID")
    operator_code: str = Field(..., description="運算子代碼")
    left_type: str = Field(..., description="左運算元類型")
    left_value: str = Field(..., description="左運算元值")
    right_type: str = Field(..., description="右運算元類型")
    right_value: str = Field(..., description="右運算元值")
    logic_node_id: str = Field(..., description="邏輯節點 ID")


class ManageStrategyGroupsAndConditionsInputDTO(BaseModel):
    """
    管理策略群組與條件輸入 DTO
    
    包含：
    - group_id: 群組 ID
    - group_name: 群組名稱
    - conditions: 條件列表
    """
    group_id: Optional[str] = Field(None, description="群組 ID（新增時為 None）")
    group_name: str = Field(..., description="群組名稱")
    conditions: List[StrategyConditionDTO] = Field(default_factory=list, description="條件列表")
    
    class Config:
        json_schema_extra = {
            "example": {
                "group_id": "group-001",
                "group_name": "趨勢追蹤策略",
                "conditions": [
                    {
                        "strategy_id": "strategy-001",
                        "operator_code": "GT",
                        "left_type": "INDICATOR",
                        "left_value": "SMA(20)",
                        "right_type": "CONSTANT",
                        "right_value": "100",
                        "logic_node_id": "node-001"
                    }
                ]
            }
        }


class ManageStrategyGroupsAndConditionsOutputDTO(BaseModel):
    """
    管理策略群組與條件輸出 DTO
    
    包含：
    - success: 是否成功
    - updated_group_id: 更新後的群組 ID
    """
    success: bool = Field(..., description="是否成功")
    updated_group_id: str = Field(..., description="更新後的群組 ID")
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "updated_group_id": "group-001"
            }
        }


