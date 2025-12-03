"""
get_backtest_history_record_dto.py - 取得回測歷史紀錄 DTO
定義取得回測歷史紀錄的輸入和輸出 DTO
"""

from pydantic import BaseModel, Field
from src.contexts.backtest.domain.entities.backtest_history import BacktestHistory


class GetBacktestHistoryRecordInputDTO(BaseModel):
    """
    取得回測歷史紀錄輸入 DTO
    
    包含：
    - backtest_record_id: 回測紀錄 ID
    """
    backtest_record_id: str = Field(..., description="回測紀錄 ID")
    
    class Config:
        json_schema_extra = {
            "example": {
                "backtest_record_id": "backtest-record-001"
            }
        }


class GetBacktestHistoryRecordOutputDTO(BaseModel):
    """
    取得回測歷史紀錄輸出 DTO
    
    包含：
    - history: 回測歷史紀錄實體
    """
    history: BacktestHistory = Field(..., description="回測歷史紀錄實體")
    
    class Config:
        json_schema_extra = {
            "example": {
                "history": {
                    "backtest_record_id": "backtest-record-001",
                    "user_id": "user-001",
                    "strategy_id": "strategy-001",
                    "backtest_id": "backtest-001",
                    "summary": {
                        "win_rate": 0.6,
                        "max_drawdown": 0.1,
                        "total_return": 0.15
                    },
                    "executed_at": "2024-12-31T10:30:00"
                }
            }
        }

