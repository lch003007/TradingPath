"""
initialize_user_capital_pool_dto.py - 初始化使用者資金池 DTO
定義初始化使用者資金池的輸入和輸出 DTO
"""

from pydantic import BaseModel, Field


class InitializeUserCapitalPoolInputDTO(BaseModel):
    """
    初始化使用者資金池輸入 DTO
    
    包含：
    - user_id: 使用者 ID
    - initial_capital: 初始資金
    """
    user_id: str = Field(..., description="使用者 ID")
    initial_capital: float = Field(..., gt=0, description="初始資金（必須大於 0）")
    
    class Config:
        json_schema_extra = {
            "example": {
                "user_id": "user-001",
                "initial_capital": 100000.0
            }
        }


class InitializeUserCapitalPoolOutputDTO(BaseModel):
    """
    初始化使用者資金池輸出 DTO
    
    包含：
    - pool_id: 資金池 ID
    - success: 是否成功
    """
    pool_id: str = Field(..., description="資金池 ID")
    success: bool = Field(..., description="是否成功")
    
    class Config:
        json_schema_extra = {
            "example": {
                "pool_id": "pool-001",
                "success": True
            }
        }


