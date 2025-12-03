"""
execute_quick_selection_dto.py - 執行快速選股 DTO
定義快速選股的輸入輸出資料傳輸物件
"""

from typing import List, Dict, Any
from pydantic import BaseModel, Field


class ExecuteQuickSelectionInputDTO(BaseModel):
    """
    執行快速選股輸入 DTO
    
    用於接收快速選股的請求參數
    """
    filters: Dict[str, Any] = Field(..., description="篩選條件字典")
    
    class Config:
        json_schema_extra = {
            "example": {
                "filters": {
                    "min_price": 10.0,
                    "max_price": 100.0,
                    "min_volume": 1000000,
                    "sector": "Technology"
                }
            }
        }


class ExecuteQuickSelectionOutputDTO(BaseModel):
    """
    執行快速選股輸出 DTO
    
    用於返回快速選股的結果
    """
    symbols: List[str] = Field(..., description="符合條件的股票代碼列表")
    
    class Config:
        json_schema_extra = {
            "example": {
                "symbols": ["AAPL", "MSFT", "GOOGL"]
            }
        }


