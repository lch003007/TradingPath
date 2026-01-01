"""
get_stock_pool_symbols_dto.py - 取得股票池 Symbols DTO
定義根據股票池 ID 取得股票池中所有 symbols 的輸入輸出 DTO
"""

from pydantic import BaseModel, Field
from typing import List


class GetStockPoolSymbolsInputDTO(BaseModel):
    """
    取得股票池 Symbols 輸入 DTO
    
    包含：
    - pool_id: 股票池 ID
    - pool_type: 股票池類型（'default' 或 'user'）
    """
    pool_id: int = Field(..., gt=0, description="股票池 ID", examples=[1])
    pool_type: str = Field(..., description="股票池類型（'default' 或 'user'）", examples=["default"])


class GetStockPoolSymbolsOutputDTO(BaseModel):
    """
    取得股票池 Symbols 輸出 DTO
    
    包含：
    - pool_id: 股票池 ID
    - pool_type: 股票池類型
    - symbols: 股票代碼列表
    """
    pool_id: int = Field(..., description="股票池 ID", examples=[1])
    pool_type: str = Field(..., description="股票池類型（'default' 或 'user'）", examples=["default"])
    symbols: List[str] = Field(..., description="股票代碼列表", examples=[["AAPL", "MSFT", "GOOGL"]])
    
    class Config:
        json_schema_extra = {
            "example": {
                "pool_id": 1,
                "pool_type": "default",
                "symbols": ["AAPL", "MSFT", "GOOGL"]
            }
        }

