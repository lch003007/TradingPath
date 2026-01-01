"""
get_backtest_capital_configs_dto.py - 取得回測資金設定列表 DTO
定義取得回測資金設定列表的輸出 DTO
"""

from datetime import datetime
from pydantic import BaseModel, Field
from decimal import Decimal


class BacktestCapitalConfigItemDTO(BaseModel):
    """
    回測資金設定項目 DTO
    
    用於列表顯示，只包含 UI 需要的欄位
    """
    id: int = Field(..., gt=0, description="設定 ID")
    name: str = Field(..., description="使用者自訂名稱（例如：保守 10 萬、激進 100 萬）")
    initial_capital: Decimal = Field(..., description="初始資金")
    created_at: datetime = Field(..., description="建立時間")
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": 1,
                "name": "保守 10 萬",
                "initial_capital": 100000,
                "created_at": "2025-01-01T10:00:00Z"
            }
        }


class GetBacktestCapitalConfigsOutputDTO(BaseModel):
    """
    取得回測資金設定列表輸出 DTO
    
    包含：
    - configs: 回測資金設定列表
    """
    configs: list[BacktestCapitalConfigItemDTO] = Field(..., description="回測資金設定列表")
    
    class Config:
        json_schema_extra = {
            "example": {
                "configs": [
                    {
                        "id": 1,
                        "name": "保守 10 萬",
                        "initial_capital": 100000,
                        "created_at": "2025-01-01T10:00:00Z"
                    },
                    {
                        "id": 2,
                        "name": "激進 100 萬",
                        "initial_capital": 1000000,
                        "created_at": "2025-01-02T09:30:00Z"
                    }
                ]
            }
        }

