"""
delete_user_stock_pool_dto.py - 刪除使用者股票池 DTO
定義刪除使用者股票池的輸入和輸出 DTO
"""

from pydantic import BaseModel, Field


class DeleteUserStockPoolInputDTO(BaseModel):
    """
    刪除使用者股票池輸入 DTO
    
    包含：
    - pool_id: 股票池 ID
    - user_id: 使用者 ID
    """
    pool_id: str = Field(..., description="股票池 ID")
    user_id: str = Field(..., description="使用者 ID")
    
    class Config:
        json_schema_extra = {
            "example": {
                "pool_id": "user-pool-001",
                "user_id": "user-001"
            }
        }


class DeleteUserStockPoolOutputDTO(BaseModel):
    """
    刪除使用者股票池輸出 DTO
    
    包含：
    - success: 是否成功
    """
    success: bool = Field(..., description="是否成功")
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True
            }
        }


