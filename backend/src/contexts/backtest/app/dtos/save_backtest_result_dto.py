"""
save_backtest_result_dto.py - 儲存回測結果 DTO
定義儲存回測結果的輸入和輸出 DTO
"""

from pydantic import BaseModel, Field


class SaveBacktestResultInputDTO(BaseModel):
    """
    儲存回測結果輸入 DTO
    
    包含：
    - backtest_id: 回測任務 ID
    - win_rate: 勝率（0.0 到 1.0 之間）
    - max_drawdown: 最大回撤（>= 0）
    - total_return: 總報酬率
    """
    backtest_id: str = Field(..., description="回測任務 ID")
    win_rate: float = Field(..., description="勝率（0.0 到 1.0 之間）", ge=0.0, le=1.0)
    max_drawdown: float = Field(..., description="最大回撤（>= 0）", ge=0.0)
    total_return: float = Field(..., description="總報酬率")
    
    class Config:
        json_schema_extra = {
            "example": {
                "backtest_id": "backtest-001",
                "win_rate": 0.6,
                "max_drawdown": 0.1,
                "total_return": 0.15
            }
        }


class SaveBacktestResultOutputDTO(BaseModel):
    """
    儲存回測結果輸出 DTO
    
    包含：
    - success: 是否成功
    """
    success: bool = Field(..., description="是否成功")
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True
            }
        }

