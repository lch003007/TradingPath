"""
query_backtest_results_dto.py - 篩選回測結果 DTO
"""

from pydantic import BaseModel, Field
from typing import List, Optional


class QueryBacktestResultsInputDTO(BaseModel):
    """
    篩選回測結果輸入 DTO
    皆為可選條件，未填則不限制
    """
    min_win_rate: Optional[float] = Field(None, description="最小勝率 (0~1)")
    max_max_drawdown: Optional[float] = Field(None, description="最大可接受回撤")
    min_total_return: Optional[float] = Field(None, description="最小總報酬率")
    min_annualized_return: Optional[float] = Field(None, description="最小年化報酬率")
    min_max_single_gain: Optional[float] = Field(None, description="單筆最大收益下限")
    max_max_single_loss: Optional[float] = Field(None, description="單筆最大虧損上限 (通常為負值)")

    class Config:
        json_schema_extra = {
            "example": {
                "min_win_rate": 0.5,
                "max_max_drawdown": 0.15,
                "min_total_return": 0.1,
                "min_annualized_return": 0.12,
                "min_max_single_gain": 0.2,
                "max_max_single_loss": -0.1,
            }
        }


class BacktestResultItemDTO(BaseModel):
    backtest_id: int
    win_rate: float
    max_drawdown: float
    total_return: float
    annualized_return: float | None = None
    max_single_gain: float | None = None
    max_single_loss: float | None = None


class QueryBacktestResultsOutputDTO(BaseModel):
    results: List[BacktestResultItemDTO]


