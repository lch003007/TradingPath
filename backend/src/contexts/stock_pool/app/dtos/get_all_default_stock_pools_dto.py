"""
get_all_default_stock_pools_dto.py - 取得所有預設股票池 DTO
定義取得所有預設股票池的輸出 DTO
"""

from pydantic import BaseModel, Field
from typing import List
from datetime import datetime


class DefaultStockPoolItemDTO(BaseModel):
    """
    預設股票池項目 DTO
    
    用於列表顯示
    """
    pool_id: int = Field(..., description="股票池 ID", examples=[1])
    name: str = Field(..., description="股票池名稱", examples=["上市股票池"])
    
    class Config:
        json_schema_extra = {
            "example": {
                "pool_id": 1,
                "name": "上市股票池"
            }
        }


class GetAllDefaultStockPoolsOutputDTO(BaseModel):
    """
    取得所有預設股票池輸出 DTO
    
    用於返回所有預設股票池列表
    """
    pools: List[DefaultStockPoolItemDTO] = Field(..., description="預設股票池列表")
    
    class Config:
        json_schema_extra = {
            "example": {
                "pools": [
                    {
                        "pool_id": 1,
                        "name": "上市股票池"
                    },
                    {
                        "pool_id": 2,
                        "name": "上櫃股票池"
                    }
                ]
            }
        }

