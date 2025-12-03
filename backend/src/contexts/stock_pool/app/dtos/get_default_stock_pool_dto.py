"""
get_default_stock_pool_dto.py - 取得預設股票池 DTO
定義取得預設股票池的輸入和輸出 DTO
"""

from pydantic import BaseModel, Field
from typing import List


class GetDefaultStockPoolInputDTO(BaseModel):
    """
    取得預設股票池輸入 DTO
    
    包含：
    - pool_id: 股票池 ID
    """
    pool_id: str = Field(..., description="股票池 ID")
    
    class Config:
        json_schema_extra = {
            "example": {
                "pool_id": "default-pool-001"
            }
        }


class DefaultStockPoolDTO(BaseModel):
    """
    預設股票池 DTO
    
    用於輸出 DTO 中表示預設股票池
    """
    pool_id: str = Field(..., description="股票池 ID")
    name: str = Field(..., description="股票池名稱")
    symbols: List[str] = Field(..., description="股票代碼列表")


class GetDefaultStockPoolOutputDTO(BaseModel):
    """
    取得預設股票池輸出 DTO
    
    包含：
    - pool: 預設股票池 DTO
    """
    pool: DefaultStockPoolDTO = Field(..., description="預設股票池 DTO")
    
    class Config:
        json_schema_extra = {
            "example": {
                "pool": {
                    "pool_id": "default-pool-001",
                    "name": "上市股票池",
                    "symbols": ["AAPL", "MSFT", "GOOGL"]
                }
            }
        }

