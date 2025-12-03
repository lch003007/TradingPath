"""
create_user_stock_pool_dto.py - 建立使用者股票池 DTO
定義建立使用者股票池的輸入和輸出 DTO
"""

from pydantic import BaseModel, Field
from typing import List


class CreateUserStockPoolInputDTO(BaseModel):
    """
    建立使用者股票池輸入 DTO
    
    包含：
    - user_id: 使用者 ID
    - name: 股票池名稱
    - symbols: 股票代碼列表
    """
    user_id: str = Field(..., description="使用者 ID")
    name: str = Field(..., description="股票池名稱")
    symbols: List[str] = Field(default_factory=list, description="股票代碼列表")
    
    class Config:
        json_schema_extra = {
            "example": {
                "user_id": "user-001",
                "name": "我的關注股票",
                "symbols": ["AAPL", "MSFT", "GOOGL"]
            }
        }


class CreateUserStockPoolOutputDTO(BaseModel):
    """
    建立使用者股票池輸出 DTO
    
    包含：
    - pool_id: 股票池 ID
    - success: 是否成功
    """
    pool_id: str = Field(..., description="股票池 ID")
    success: bool = Field(..., description="是否成功")
    
    class Config:
        json_schema_extra = {
            "example": {
                "pool_id": "user-pool-001",
                "success": True
            }
        }


