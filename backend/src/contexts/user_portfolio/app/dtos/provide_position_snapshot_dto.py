"""
provide_position_snapshot_dto.py - 提供持倉快照 DTO
定義提供持倉快照的輸入和輸出 DTO
"""

from pydantic import BaseModel, Field
from datetime import datetime


class PositionSnapshotDTO(BaseModel):
    """
    持倉快照 DTO
    
    用於輸出 DTO 中表示持倉快照
    """
    strategy_id: int = Field(..., gt=0, description="策略 ID（整數）")
    symbol: str = Field(..., description="股票代碼")
    quantity: float = Field(..., ge=0, description="持倉數量")
    avg_price: float = Field(..., ge=0, description="平均價格")
    value: float = Field(..., ge=0, description="持倉價值")
    fetched_at: datetime = Field(..., description="快照建立時間")


class ProvidePositionSnapshotInputDTO(BaseModel):
    """
    提供持倉快照輸入 DTO
    
    包含：
    - strategy_id: 策略 ID
    - user_id: 使用者 ID
    - symbol: 股票代碼
    """
    strategy_id: int = Field(..., gt=0, description="策略 ID（整數）")
    user_id: int = Field(..., gt=0, description="使用者 ID（必須為正整數）")
    symbol: str = Field(..., description="股票代碼")
    
    class Config:
        json_schema_extra = {
            "example": {
                "strategy_id": 1,
                "user_id": 1,
                "symbol": "AAPL"
            }
        }


class ProvidePositionSnapshotOutputDTO(BaseModel):
    """
    提供持倉快照輸出 DTO
    
    包含：
    - snapshot: 持倉快照 DTO
    """
    snapshot: PositionSnapshotDTO = Field(..., description="持倉快照 DTO")
    
    class Config:
        json_schema_extra = {
            "example": {
                "snapshot": {
                    "strategy_id": 1,
                    "symbol": "AAPL",
                    "quantity": 100.0,
                    "avg_price": 150.0,
                    "value": 15000.0,
                    "fetched_at": "2024-01-15T10:30:00"
                }
            }
        }








