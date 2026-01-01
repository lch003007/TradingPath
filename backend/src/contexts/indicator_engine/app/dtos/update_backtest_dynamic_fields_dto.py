"""
update_backtest_dynamic_fields_dto.py - 更新回測動態欄位 DTO
定義更新回測動態欄位的輸入和輸出 DTO
"""

from pydantic import BaseModel, Field, ConfigDict
from datetime import date as dt_date
from typing import List
from src.contexts.indicator_engine.domain.entities.dynamic_field import DynamicField


class UpdateBacktestDynamicFieldsInputDTO(BaseModel):
    """
    更新回測動態欄位輸入 DTO
    
    包含：
    - backtest_id: 回測 ID
    - symbol: 股票代碼
    - date: 日期
    """
    backtest_id: int = Field(..., description="回測 ID")
    symbol: str = Field(..., description="股票代碼")
    date: dt_date = Field(..., description="日期")
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "backtest_id": 1,
                "symbol": "AAPL",
                "date": "2024-01-15"
            }
        }
    )


class UpdateBacktestDynamicFieldsOutputDTO(BaseModel):
    """
    更新回測動態欄位輸出 DTO
    
    包含：
    - fields: 更新後的動態欄位列表
    """
    fields: List[DynamicField] = Field(..., description="更新後的動態欄位列表")
    
    model_config = ConfigDict(
        arbitrary_types_allowed=True,
        json_schema_extra={
            "example": {
                "fields": [
                    {
                        "id": 0,
                        "backtest_id": 1,
                        "symbol": "AAPL",
                        "date": "2024-01-15",
                        "field_name": "position_size",
                        "value": 100.0
                    }
                ]
            }
        }
    )








