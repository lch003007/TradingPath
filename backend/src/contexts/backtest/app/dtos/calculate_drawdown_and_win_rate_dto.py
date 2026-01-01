"""
calculate_drawdown_and_win_rate_dto.py - 計算回撤與勝率 DTO
定義計算回撤與勝率的輸入和輸出 DTO
"""

from pydantic import BaseModel, Field


class CalculateDrawdownAndWinRateInputDTO(BaseModel):
    """
    計算回撤與勝率輸入 DTO
    
    包含：
    - backtest_id: 回測任務 ID
    """
    backtest_id: int = Field(..., gt=0, description="回測任務 ID（整數）")
    
    class Config:
        json_schema_extra = {
            "example": {
                "backtest_id": "backtest-001"
            }
        }


class CalculateDrawdownAndWinRateOutputDTO(BaseModel):
    """
    計算回撤與勝率輸出 DTO
    
    包含：
    - win_rate: 勝率（0.0 到 1.0 之間）
    - max_drawdown: 最大回撤（>= 0）
    """
    win_rate: float = Field(..., description="勝率（0.0 到 1.0 之間）", ge=0.0, le=1.0)
    max_drawdown: float = Field(..., description="最大回撤（>= 0）", ge=0.0)
    
    class Config:
        json_schema_extra = {
            "example": {
                "win_rate": 0.6,
                "max_drawdown": 0.1
            }
        }

