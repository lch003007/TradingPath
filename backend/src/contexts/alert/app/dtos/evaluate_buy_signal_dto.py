"""
evaluate_buy_signal_dto.py - 評估買入訊號 DTO
定義評估買入訊號的輸入和輸出 DTO
"""

from typing import Optional
from pydantic import BaseModel, Field


class StrategySignalDTO(BaseModel):
    """
    策略訊號 DTO
    
    用於在應用層傳輸策略訊號資料
    """
    strategy_id: str
    symbol: str
    signal_type: str
    timestamp: str


class EvaluateBuySignalInputDTO(BaseModel):
    """
    評估買入訊號輸入 DTO
    
    包含：
    - strategy_id: 策略 ID
    - symbol: 股票代碼
    """
    strategy_id: str = Field(..., description="策略 ID")
    symbol: str = Field(..., description="股票代碼")
    
    class Config:
        json_schema_extra = {
            "example": {
                "strategy_id": "strategy-001",
                "symbol": "AAPL"
            }
        }


class EvaluateBuySignalOutputDTO(BaseModel):
    """
    評估買入訊號輸出 DTO
    
    包含：
    - signal: 策略訊號 DTO（如果產生訊號則不為 None）
    """
    signal: Optional[StrategySignalDTO] = Field(None, description="策略訊號 DTO（如果產生訊號則不為 None）")
    
    class Config:
        json_schema_extra = {
            "example": {
                "signal": {
                    "strategy_id": "strategy-001",
                    "symbol": "AAPL",
                    "signal_type": "BUY",
                    "timestamp": "2024-01-15T10:30:00"
                }
            }
        }


