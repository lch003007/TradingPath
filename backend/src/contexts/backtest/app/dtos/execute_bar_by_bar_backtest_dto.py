"""
execute_bar_by_bar_backtest_dto.py - 執行逐K回測 DTO
定義執行逐K回測的輸入和輸出 DTO
"""

from pydantic import BaseModel, Field


class ExecuteBarByBarBacktestInputDTO(BaseModel):
    """
    執行逐K回測輸入 DTO
    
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


class ExecuteBarByBarBacktestOutputDTO(BaseModel):
    """
    執行逐K回測輸出 DTO
    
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

