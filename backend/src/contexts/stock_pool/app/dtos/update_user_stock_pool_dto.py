"""
update_user_stock_pool_dto.py - 更新使用者股票池 DTO
定義更新使用者股票池的輸入和輸出 DTO
"""

from pydantic import BaseModel, Field
from typing import List
from datetime import datetime


class UpdateUserStockPoolInputDTO(BaseModel):
    """
    更新使用者股票池輸入 DTO
    
    包含：
    - pool_id: 股票池 ID
    - user_id: 使用者 ID
    - name: 股票池名稱
    - symbols: 股票代碼列表
    """
    pool_id: str = Field(..., description="股票池 ID")
    user_id: str = Field(..., description="使用者 ID")
    name: str = Field(..., description="股票池名稱")
    symbols: List[str] = Field(..., description="股票代碼列表")
    
    class Config:
        json_schema_extra = {
            "example": {
                "pool_id": "user-pool-001",
                "user_id": "user-001",
                "name": "更新後的股票池名稱",
                "symbols": ["AAPL", "MSFT", "GOOGL", "AMZN"]
            }
        }


class UpdateUserStockPoolOutputDTO(BaseModel):
    """
    更新使用者股票池輸出 DTO
    
    包含：
    - success: 是否成功
    - updated_at: 更新時間
    """
    success: bool = Field(..., description="是否成功")
    updated_at: datetime = Field(..., description="更新時間")
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "updated_at": "2024-01-15T10:30:00"
            }
        }


