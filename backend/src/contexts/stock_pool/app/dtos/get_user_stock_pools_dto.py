"""
get_user_stock_pools_dto.py - 取得使用者所有股票池 DTO
定義取得使用者所有股票池的輸出 DTO
"""

from pydantic import BaseModel, Field
from typing import List
from datetime import datetime


class UserStockPoolItemDTO(BaseModel):
    """
    使用者股票池項目 DTO
    
    用於列表顯示，包含基本資訊
    """
    pool_id: int = Field(..., description="股票池 ID")
    name: str = Field(..., description="股票池名稱")
    symbol_count: int = Field(..., description="股票數量")
    updated_at: datetime = Field(..., description="更新時間")
    
    class Config:
        json_schema_extra = {
            "example": {
                "pool_id": 1,
                "name": "我的關注股票",
                "symbol_count": 5,
                "updated_at": "2024-01-15T10:30:00"
            }
        }


class GetUserStockPoolsOutputDTO(BaseModel):
    """
    取得使用者所有股票池輸出 DTO
    
    包含：
    - pools: 使用者股票池列表（包含 pool_id, name, symbol_count, updated_at）
    """
    pools: List[UserStockPoolItemDTO] = Field(..., description="使用者股票池列表")
    
    class Config:
        json_schema_extra = {
            "example": {
                "pools": [
                    {
                        "pool_id": 1,
                        "name": "我的關注股票",
                        "symbol_count": 3,
                        "updated_at": "2024-01-15T10:30:00"
                    },
                    {
                        "pool_id": 2,
                        "name": "科技股組合",
                        "symbol_count": 5,
                        "updated_at": "2024-01-16T14:20:00"
                    }
                ]
            }
        }

