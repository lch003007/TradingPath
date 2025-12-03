"""
detect_new_market_stocks_dto.py - 檢測新市場股票 DTO
定義檢測新市場股票的輸入和輸出 DTO
"""

from pydantic import BaseModel, Field
from typing import List


class DetectNewMarketStocksInputDTO(BaseModel):
    """
    檢測新市場股票輸入 DTO
    
    無需輸入參數
    """
    pass
    
    class Config:
        json_schema_extra = {
            "example": {}
        }


class DetectNewMarketStocksOutputDTO(BaseModel):
    """
    檢測新市場股票輸出 DTO
    
    包含：
    - new_symbols: 新增股票代碼列表
    """
    new_symbols: List[str] = Field(..., description="新增股票代碼列表")
    
    class Config:
        json_schema_extra = {
            "example": {
                "new_symbols": ["AAPL", "GOOGL", "MSFT"]
            }
        }




