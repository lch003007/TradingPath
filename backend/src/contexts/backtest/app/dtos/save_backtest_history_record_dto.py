"""
save_backtest_history_record_dto.py - 儲存回測歷史紀錄 DTO
定義儲存回測歷史紀錄的輸入和輸出 DTO
"""

from typing import Dict, Any
from pydantic import BaseModel, Field


class SaveBacktestHistoryRecordInputDTO(BaseModel):
    """
    儲存回測歷史紀錄輸入 DTO
    
    包含：
    - user_id: 使用者 ID
    - strategy_id: 策略 ID
    - backtest_id: 回測任務 ID
    - summary: 回測摘要（字典格式）
    """
    user_id: int = Field(..., gt=0, description="使用者 ID（整數）")
    strategy_id: int = Field(..., gt=0, description="策略 ID（整數）")
    backtest_id: int = Field(..., gt=0, description="回測任務 ID（整數）")
    summary: Dict[str, Any] = Field(..., description="回測摘要（字典格式）")
    
    class Config:
        json_schema_extra = {
            "example": {
                "user_id": 1,
                "strategy_id": 1,
                "backtest_id": 1,
                "summary": {
                    "win_rate": 0.6,
                    "max_drawdown": 0.1,
                    "total_return": 0.15
                }
            }
        }


class SaveBacktestHistoryRecordOutputDTO(BaseModel):
    """
    儲存回測歷史紀錄輸出 DTO
    
    包含：
    - backtest_record_id: 回測紀錄 ID
    - success: 是否成功
    """
    backtest_record_id: int = Field(..., gt=0, description="回測紀錄 ID（整數）")
    success: bool = Field(..., description="是否成功")
    
    class Config:
        json_schema_extra = {
            "example": {
                "backtest_record_id": 1,
                "success": True
            }
        }

