"""
manage_strategy_position_dto.py - 管理策略持倉 DTO
定義管理策略持倉的輸入和輸出 DTO
"""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class StrategyPositionDTO(BaseModel):
    """
    策略持倉 DTO
    
    用於輸出 DTO 中表示策略持倉
    """
    position_id: str = Field(..., description="持倉 ID")
    strategy_id: str = Field(..., description="策略 ID")
    user_id: str = Field(..., description="使用者 ID")
    symbol: str = Field(..., description="股票代碼")
    quantity: float = Field(..., ge=0, description="持倉數量")
    avg_price: float = Field(..., ge=0, description="平均價格")
    updated_at: datetime = Field(..., description="更新時間")


class ManageStrategyPositionInputDTO(BaseModel):
    """
    管理策略持倉輸入 DTO
    
    包含：
    - position_id: 持倉 ID（可選，如果為 None 則建立新的持倉）
    - strategy_id: 策略 ID
    - user_id: 使用者 ID
    - symbol: 股票代碼
    - quantity: 持倉數量
    - avg_price: 平均價格
    """
    position_id: Optional[str] = Field(None, description="持倉 ID（可選，如果為 None 則建立新的持倉）")
    strategy_id: str = Field(..., description="策略 ID")
    user_id: str = Field(..., description="使用者 ID")
    symbol: str = Field(..., description="股票代碼")
    quantity: float = Field(..., ge=0, description="持倉數量")
    avg_price: float = Field(..., gt=0, description="平均價格（必須大於 0）")
    
    class Config:
        json_schema_extra = {
            "example": {
                "position_id": None,
                "strategy_id": "strategy-001",
                "user_id": "user-001",
                "symbol": "AAPL",
                "quantity": 100.0,
                "avg_price": 150.0
            }
        }


class ManageStrategyPositionOutputDTO(BaseModel):
    """
    管理策略持倉輸出 DTO
    
    包含：
    - position: 策略持倉 DTO
    """
    position: StrategyPositionDTO = Field(..., description="策略持倉 DTO")
    
    class Config:
        json_schema_extra = {
            "example": {
                "position": {
                    "position_id": "position-001",
                    "strategy_id": "strategy-001",
                    "user_id": "user-001",
                    "symbol": "AAPL",
                    "quantity": 100.0,
                    "avg_price": 150.0,
                    "updated_at": "2024-01-15T10:30:00"
                }
            }
        }








