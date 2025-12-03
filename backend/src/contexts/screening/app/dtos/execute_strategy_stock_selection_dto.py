"""
execute_strategy_stock_selection_dto.py - 執行策略選股 DTO
定義策略選股的輸入輸出資料傳輸物件
"""

from typing import List, Dict, Any
from pydantic import BaseModel, Field


class ExecuteStrategyStockSelectionInputDTO(BaseModel):
    """
    執行策略選股輸入 DTO
    
    用於接收策略選股的請求參數
    """
    strategy_id: str = Field(..., description="策略 ID")
    parameters: Dict[str, Any] = Field(default_factory=dict, description="策略參數字典")
    
    class Config:
        json_schema_extra = {
            "example": {
                "strategy_id": "strategy-001",
                "parameters": {
                    "min_score": 0.7,
                    "max_positions": 10,
                    "risk_level": "medium"
                }
            }
        }


class ExecuteStrategyStockSelectionOutputDTO(BaseModel):
    """
    執行策略選股輸出 DTO
    
    用於返回策略選股的結果
    """
    symbols: List[str] = Field(..., description="符合策略條件的股票代碼列表")
    
    class Config:
        json_schema_extra = {
            "example": {
                "symbols": ["AAPL", "MSFT", "GOOGL", "AMZN"]
            }
        }


