"""
provide_stock_pool_snapshot_dto.py - 提供股票池快照 DTO
定義提供股票池快照的輸入和輸出 DTO
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Tuple
from datetime import datetime


class ProvideStockPoolSnapshotInputDTO(BaseModel):
    """
    提供股票池快照輸入 DTO
    
    包含：
    - pool_id: 股票池 ID
    - type: 股票池類型（"default" 或 "user"）
    - user_id: 使用者 ID（當 type 為 "user" 時需要）
    """
    pool_id: str = Field(..., description="股票池 ID")
    type: str = Field(..., description="股票池類型（'default' 或 'user'）")
    user_id: Optional[str] = Field(None, description="使用者 ID（當 type 為 'user' 時需要）")
    
    class Config:
        json_schema_extra = {
            "example": {
                "pool_id": "default-pool-001",
                "type": "default",
                "user_id": None
            }
        }


class StockPoolSnapshotDTO(BaseModel):
    """
    股票池快照 DTO
    
    用於輸出 DTO 中表示股票池快照
    """
    pool_id: str = Field(..., description="股票池 ID")
    name: str = Field(..., description="股票池名稱")
    symbols: List[str] = Field(..., description="股票代碼列表")
    fetched_at: datetime = Field(..., description="快照建立時間")


class ProvideStockPoolSnapshotOutputDTO(BaseModel):
    """
    提供股票池快照輸出 DTO
    
    包含：
    - snapshot: 股票池快照 DTO
    """
    snapshot: StockPoolSnapshotDTO = Field(..., description="股票池快照 DTO")
    
    class Config:
        json_schema_extra = {
            "example": {
                "snapshot": {
                    "pool_id": "default-pool-001",
                    "name": "上市股票池",
                    "symbols": ["AAPL", "MSFT", "GOOGL"],
                    "fetched_at": "2024-01-15T10:30:00"
                }
            }
        }

