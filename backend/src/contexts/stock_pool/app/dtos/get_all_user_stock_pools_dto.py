"""
get_all_user_stock_pools_dto.py - 取得使用者所有股票池 DTO
定義取得使用者所有股票池的輸出 DTO
"""

from pydantic import BaseModel, Field
from typing import List
from datetime import datetime


class UserStockPoolItemDTO(BaseModel):
    """
    使用者股票池項目 DTO
    
    用於列表顯示
    """
    pool_id: int = Field(..., description="股票池 ID", examples=[1])
    name: str = Field(..., description="股票池名稱", examples=["我的關注股票"])
    updated_at: datetime = Field(..., description="更新時間")
    
    class Config:
        json_schema_extra = {
            "example": {
                "pool_id": 1,
                "name": "我的關注股票",
                "updated_at": "2024-01-15T10:30:00Z"
            }
        }


class GetAllUserStockPoolsOutputDTO(BaseModel):
    """
    取得使用者所有股票池輸出 DTO
    
    用於返回使用者所有股票池列表
    """
    pools: List[UserStockPoolItemDTO] = Field(..., description="使用者股票池列表")
    
    class Config:
        json_schema_extra = {
            "example": {
                "pools": [
                    {
                        "pool_id": 1,
                        "name": "我的關注股票",
                        "updated_at": "2024-01-15T10:30:00Z"
                    },
                    {
                        "pool_id": 2,
                        "name": "科技股組合",
                        "updated_at": "2024-01-16T14:20:00Z"
                    }
                ]
            }
        }

