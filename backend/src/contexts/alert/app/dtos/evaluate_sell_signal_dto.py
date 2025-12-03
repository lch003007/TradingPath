"""
evaluate_sell_signal_dto.py - 評估賣出訊號 DTO
定義評估賣出訊號的輸入和輸出 DTO
"""

from typing import Optional
from pydantic import BaseModel, Field
from .evaluate_buy_signal_dto import StrategySignalDTO


class EvaluateSellSignalInputDTO(BaseModel):
    """
    評估賣出訊號輸入 DTO
    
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


class EvaluateSellSignalOutputDTO(BaseModel):
    """
    評估賣出訊號輸出 DTO
    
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
                    "signal_type": "SELL",
                    "timestamp": "2024-01-15T10:30:00"
                }
            }
        }


