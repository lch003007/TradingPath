"""
create_backtest_task_dto.py - 創建回測任務 DTO
定義創建回測任務的輸入和輸出 DTO
"""

from datetime import date
from pydantic import BaseModel, Field
from typing import Optional


class CreateBacktestTaskInputDTO(BaseModel):
    """
    創建回測任務輸入 DTO
    
    包含：
    - strategy_id: 策略 ID
    - user_capital_pool_id: 使用者資金池 ID
    - start_date: 回測開始日期
    - end_date: 回測結束日期
    - backtest_id: 回測任務 ID（可選，如果不提供則由系統生成）
    """
    strategy_id: int = Field(..., gt=0, description="策略 ID（整數）")
    user_capital_pool_id: int = Field(..., gt=0, description="使用者資金池 ID（整數）")
    start_date: date = Field(..., description="回測開始日期")
    end_date: date = Field(..., description="回測結束日期")
    backtest_id: Optional[int] = Field(None, gt=0, description="回測任務 ID（可選，如果不提供則由資料庫自動生成）")
    
    class Config:
        json_schema_extra = {
            "example": {
                "strategy_id": 1,
                "user_capital_pool_id": 1,
                "start_date": "2024-01-01",
                "end_date": "2024-12-31",
                "backtest_id": None
            }
        }


class BacktestTaskDTO(BaseModel):
    """
    回測任務 DTO
    
    包含：
    - backtest_id: 回測任務 ID
    - strategy_id: 策略 ID
    - user_capital_pool_id: 使用者資金池 ID
    - start_date: 回測開始日期
    - end_date: 回測結束日期
    """
    backtest_id: int = Field(..., gt=0, description="回測任務 ID（整數）")
    strategy_id: int = Field(..., gt=0, description="策略 ID（整數）")
    user_capital_pool_id: int = Field(..., gt=0, description="使用者資金池 ID（整數）")
    start_date: date = Field(..., description="回測開始日期")
    end_date: date = Field(..., description="回測結束日期")
    
    class Config:
        json_schema_extra = {
            "example": {
                "backtest_id": 1,
                "strategy_id": 1,
                "user_capital_pool_id": 1,
                "start_date": "2024-01-01",
                "end_date": "2024-12-31"
            }
        }


class CreateBacktestTaskOutputDTO(BaseModel):
    """
    創建回測任務輸出 DTO
    
    包含：
    - backtest_task: 回測任務 DTO
    """
    backtest_task: BacktestTaskDTO = Field(..., description="回測任務 DTO")
    
    class Config:
        json_schema_extra = {
            "example": {
                "backtest_task": {
                    "backtest_id": 1,
                    "strategy_id": 1,
                    "user_capital_pool_id": 1,
                    "start_date": "2024-01-01",
                    "end_date": "2024-12-31"
                }
            }
        }

