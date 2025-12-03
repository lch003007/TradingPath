"""
apply_user_stock_pool_dto.py - 套用使用者股票池 DTO
定義套用使用者股票池的輸入輸出資料傳輸物件
"""

from typing import List, Optional
from pydantic import BaseModel, Field


class ApplyUserStockPoolInputDTO(BaseModel):
    """
    套用使用者股票池輸入 DTO
    
    用於接收套用使用者股票池的請求參數
    """
    user_id: str = Field(..., description="使用者 ID")
    pool_id: str = Field(..., description="股票池 ID")
    symbols: List[str] = Field(..., description="選股結果股票代碼列表")
    mode: str = Field(..., description="套用模式：INTERSECTION、FILTER、PRIORITY")
    
    class Config:
        json_schema_extra = {
            "example": {
                "user_id": "user-001",
                "pool_id": "pool-001",
                "symbols": ["AAPL", "MSFT", "GOOGL"],
                "mode": "INTERSECTION"
            }
        }


class ApplyUserStockPoolOutputDTO(BaseModel):
    """
    套用使用者股票池輸出 DTO
    
    用於返回套用使用者股票池後的結果
    """
    symbols: List[str] = Field(..., description="套用股票池策略後的股票代碼列表")
    
    class Config:
        json_schema_extra = {
            "example": {
                "symbols": ["AAPL", "MSFT"]
            }
        }


