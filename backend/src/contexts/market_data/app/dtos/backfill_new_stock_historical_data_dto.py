"""
backfill_new_stock_historical_data_dto.py - 回填新股票歷史資料 DTO
定義回填新股票歷史資料的輸入和輸出 DTO
"""

from pydantic import BaseModel, Field
from typing import List


class BackfillNewStockHistoricalDataInputDTO(BaseModel):
    """
    回填新股票歷史資料輸入 DTO
    
    包含：
    - symbols: 股票代碼列表
    """
    symbols: List[str] = Field(..., min_items=1, description="股票代碼列表")
    
    class Config:
        json_schema_extra = {
            "example": {
                "symbols": ["AAPL", "GOOGL"]
            }
        }


class BackfillNewStockHistoricalDataOutputDTO(BaseModel):
    """
    回填新股票歷史資料輸出 DTO
    
    包含：
    - success: 是否成功
    - kline_records: K 線記錄數
    - fundamental_records: 基本面記錄數
    """
    success: bool = Field(..., description="是否成功")
    kline_records: int = Field(..., description="K 線記錄數")
    fundamental_records: int = Field(..., description="基本面記錄數")
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "kline_records": 500,
                "fundamental_records": 100
            }
        }




