"""
add_symbol_to_user_stock_pool_dto.py - 新增 Symbol 到使用者股票池 DTO
定義新增 Symbol 到使用者股票池的輸入輸出 DTO
"""

from pydantic import BaseModel, Field
from typing import List
from datetime import datetime


class AddSymbolToUserStockPoolInputDTO(BaseModel):
    """
    新增 Symbol 到使用者股票池輸入 DTO
    
    包含：
    - pool_id: 股票池 ID
    - symbol: 要新增的股票代碼
    注意：user_id 會從 JWT token 中自動取得，不需要在此傳遞
    """
    pool_id: int = Field(..., gt=0, description="股票池 ID", examples=[1])
    symbol: str = Field(..., min_length=1, description="要新增的股票代碼", examples=["AAPL"])
    
    class Config:
        json_schema_extra = {
            "example": {
                "pool_id": 1,
                "symbol": "AAPL"
            }
        }


class AddSymbolToUserStockPoolOutputDTO(BaseModel):
    """
    新增 Symbol 到使用者股票池輸出 DTO
    
    包含：
    - pool_id: 股票池 ID
    - success: 是否成功
    - symbols: 更新後的股票代碼列表
    - updated_at: 更新時間
    """
    pool_id: int = Field(..., description="股票池 ID", examples=[1])
    success: bool = Field(..., description="是否成功", examples=[True])
    symbols: List[str] = Field(..., description="更新後的股票代碼列表", examples=[["AAPL", "MSFT", "GOOGL"]])
    updated_at: datetime = Field(..., description="更新時間")
    
    class Config:
        json_schema_extra = {
            "example": {
                "pool_id": 1,
                "success": True,
                "symbols": ["AAPL", "MSFT", "GOOGL"],
                "updated_at": "2024-01-15T10:30:00"
            }
        }
