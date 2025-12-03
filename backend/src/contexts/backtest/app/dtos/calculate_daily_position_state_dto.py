"""
calculate_daily_position_state_dto.py - 計算每日持倉狀態 DTO
定義計算每日持倉狀態的輸入和輸出 DTO
"""

from datetime import date
from pydantic import BaseModel, Field
from src.contexts.backtest.domain.entities.position_snapshot import PositionSnapshot


class CalculateDailyPositionStateInputDTO(BaseModel):
    """
    計算每日持倉狀態輸入 DTO
    
    包含：
    - backtest_id: 回測任務 ID
    - symbol: 股票代碼
    - date: 日期
    """
    backtest_id: str = Field(..., description="回測任務 ID")
    symbol: str = Field(..., description="股票代碼")
    date: date = Field(..., description="日期")
    
    class Config:
        json_schema_extra = {
            "example": {
                "backtest_id": "backtest-001",
                "symbol": "AAPL",
                "date": "2024-01-15"
            }
        }


class CalculateDailyPositionStateOutputDTO(BaseModel):
    """
    計算每日持倉狀態輸出 DTO
    
    包含：
    - state: 持倉快照實體
    """
    state: PositionSnapshot = Field(..., description="持倉快照實體")
    
    class Config:
        json_schema_extra = {
            "example": {
                "state": {
                    "backtest_id": "backtest-001",
                    "symbol": "AAPL",
                    "date": "2024-01-15",
                    "quantity": 100.0,
                    "avg_price": 150.0,
                    "value": 15000.0
                }
            }
        }

