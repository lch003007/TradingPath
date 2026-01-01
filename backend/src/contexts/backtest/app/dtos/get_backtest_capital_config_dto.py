"""
get_backtest_capital_config_dto.py - 取得單一回測資金設定 DTO
定義取得單一回測資金設定的輸出 DTO
"""

from pydantic import BaseModel, Field
from decimal import Decimal


class GetBacktestCapitalConfigOutputDTO(BaseModel):
    """
    取得單一回測資金設定輸出 DTO
    
    用於回測引擎啟動時，只包含必要的欄位
    """
    id: int = Field(..., gt=0, description="設定 ID")
    name: str = Field(..., description="使用者自訂名稱（例如：保守 10 萬、激進 100 萬）")
    initial_capital: Decimal = Field(..., description="初始資金")
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": 2,
                "name": "激進 100 萬",
                "initial_capital": 1000000
            }
        }

