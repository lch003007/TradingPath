"""
get_indicator_cache_dto.py - 取得指標快取 DTO
定義取得指標快取的輸入和輸出 DTO
"""

from pydantic import BaseModel, Field, ConfigDict
from datetime import date as dt_date
from typing import Optional


class GetIndicatorCacheInputDTO(BaseModel):
    """
    取得指標快取輸入 DTO
    
    包含：
    - symbol: 股票代碼
    - date: 日期
    - indicator_name: 指標名稱
    - params_hash: 參數 hash
    """
    symbol: str = Field(..., description="股票代碼")
    date: dt_date = Field(..., description="日期")
    indicator_name: str = Field(..., description="指標名稱")
    params_hash: str = Field(..., description="參數 hash")
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "symbol": "AAPL",
                "date": "2024-01-15",
                "indicator_name": "SMA",
                "params_hash": "abc123"
            }
        }
    )


class GetIndicatorCacheOutputDTO(BaseModel):
    """
    取得指標快取輸出 DTO
    
    包含：
    - cached_value: 快取的指標值（若不存在則為 null）
    """
    cached_value: Optional[float] = Field(None, description="快取的指標值")
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "cached_value": 150.5
            }
        }
    )








