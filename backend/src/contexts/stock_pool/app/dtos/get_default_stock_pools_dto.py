"""
get_default_stock_pools_dto.py - 取得所有預設股票池 DTO
定義取得所有預設股票池的輸出 DTO
"""

from pydantic import BaseModel, Field
from typing import List
from .get_default_stock_pool_dto import DefaultStockPoolDTO


class GetDefaultStockPoolsOutputDTO(BaseModel):
    """
    取得所有預設股票池輸出 DTO
    
    包含：
    - pools: 預設股票池列表（包含 pool_id, name, symbols）
    """
    pools: List[DefaultStockPoolDTO] = Field(..., description="預設股票池列表")
    
    class Config:
        json_schema_extra = {
            "example": {
                "pools": [
                    {
                        "pool_id": 1,
                        "name": "上市股票池",
                        "symbols": ["AAPL", "MSFT", "GOOGL"]
                    },
                    {
                        "pool_id": 2,
                        "name": "上櫃股票池",
                        "symbols": ["TWTR", "NFLX", "META"]
                    }
                ]
            }
        }

