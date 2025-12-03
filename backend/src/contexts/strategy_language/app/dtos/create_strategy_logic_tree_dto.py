"""
create_strategy_logic_tree_dto.py - 建立策略邏輯樹 DTO
定義建立策略邏輯樹的輸入和輸出 DTO
"""

from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional


class LogicTreeNodeDTO(BaseModel):
    """
    邏輯樹節點 DTO
    用於 DTO 傳輸的邏輯樹節點結構
    """
    id: str = Field(..., description="節點 ID")
    parent_id: Optional[str] = Field(None, description="父節點 ID")
    children_ids: List[str] = Field(default_factory=list, description="子節點 ID 列表")
    condition_id: Optional[str] = Field(None, description="條件 ID")


class CreateStrategyLogicTreeInputDTO(BaseModel):
    """
    建立策略邏輯樹輸入 DTO
    
    包含：
    - strategy_id: 策略 ID
    - logic_tree: 邏輯樹節點列表
    """
    strategy_id: str = Field(..., description="策略 ID")
    logic_tree: List[LogicTreeNodeDTO] = Field(..., description="邏輯樹節點列表")
    
    class Config:
        json_schema_extra = {
            "example": {
                "strategy_id": "strategy-001",
                "logic_tree": [
                    {
                        "id": "node-001",
                        "parent_id": None,
                        "children_ids": ["node-002", "node-003"],
                        "condition_id": None
                    }
                ]
            }
        }


class CreateStrategyLogicTreeOutputDTO(BaseModel):
    """
    建立策略邏輯樹輸出 DTO
    
    包含：
    - success: 是否成功
    - root_logic_node_id: 根節點 ID
    """
    success: bool = Field(..., description="是否成功")
    root_logic_node_id: str = Field(..., description="根節點 ID")
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "root_logic_node_id": "node-001"
            }
        }


