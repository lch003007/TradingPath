"""
calculate_technical_indicator_dto.py - 計算技術指標 DTO
定義計算技術指標的輸入和輸出 DTO
"""

from pydantic import BaseModel, Field
from datetime import date
from typing import Dict


class CalculateTechnicalIndicatorInputDTO(BaseModel):
    """
    計算技術指標輸入 DTO
    
    包含：
    - symbol: 股票代碼
    - date: 日期
    - indicator_name: 指標名稱（例如 "SMA", "EMA", "RSI"）
    - parameters: 指標參數字典（例如 {"period": 20}）
    """
    symbol: str = Field(..., description="股票代碼")
    date: date = Field(..., description="日期")
    indicator_name: str = Field(..., description="指標名稱")
    parameters: Dict[str, float] = Field(..., description="指標參數字典")
    
    class Config:
        json_schema_extra = {
            "example": {
                "symbol": "AAPL",
                "date": "2024-01-15",
                "indicator_name": "SMA",
                "parameters": {"period": 20}
            }
        }


class CalculateTechnicalIndicatorOutputDTO(BaseModel):
    """
    計算技術指標輸出 DTO
    
    包含：
    - value: 指標計算結果值
    """
    value: float = Field(..., description="指標計算結果值")
    
    class Config:
        json_schema_extra = {
            "example": {
                "value": 150.5
            }
        }








