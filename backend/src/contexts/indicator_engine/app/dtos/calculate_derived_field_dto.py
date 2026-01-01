"""
calculate_derived_field_dto.py - 計算衍生欄位 DTO
定義計算衍生欄位的輸入和輸出 DTO
"""

from pydantic import BaseModel, Field, ConfigDict
from datetime import date as dt_date


class CalculateDerivedFieldInputDTO(BaseModel):
    """
    計算衍生欄位輸入 DTO
    
    包含：
    - symbol: 股票代碼
    - date: 日期
    - field_name: 欄位名稱（例如 "price_change_ratio", "volume_ma_ratio"）
    - expression: 計算表達式（例如 "close / open - 1"）
    """
    symbol: str = Field(..., description="股票代碼")
    date: dt_date = Field(..., description="日期")
    field_name: str = Field(..., description="欄位名稱")
    expression: str = Field(..., description="計算表達式")
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "symbol": "AAPL",
                "date": "2024-01-15",
                "field_name": "price_change_ratio",
                "expression": "close / open - 1"
            }
        }
    )


class CalculateDerivedFieldOutputDTO(BaseModel):
    """
    計算衍生欄位輸出 DTO
    
    包含：
    - value: 衍生欄位計算結果值
    """
    value: float = Field(..., description="衍生欄位計算結果值")
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "value": 0.05
            }
        }
    )








