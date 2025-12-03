"""
generate_selection_result_dto.py - 生成選股結果 DTO
定義生成選股結果的輸入輸出資料傳輸物件
"""

from typing import List
from datetime import datetime
from pydantic import BaseModel, Field


class GenerateSelectionResultInputDTO(BaseModel):
    """
    生成選股結果輸入 DTO
    
    用於接收生成選股結果的請求參數
    """
    user_id: str = Field(..., description="使用者 ID")
    type: str = Field(..., description="選股結果類型：QUICK、STRATEGY、SMART、AI")
    symbols: List[str] = Field(..., description="股票代碼列表（必須非空）")
    
    class Config:
        json_schema_extra = {
            "example": {
                "user_id": "user-001",
                "type": "QUICK",
                "symbols": ["AAPL", "MSFT", "GOOGL"]
            }
        }


class StockSelectionResultDTO(BaseModel):
    """
    選股結果 DTO
    
    用於返回選股結果的資料結構
    """
    selection_id: str = Field(..., description="選股結果 ID")
    user_id: str = Field(..., description="使用者 ID")
    type: str = Field(..., description="選股結果類型")
    symbols: List[str] = Field(..., description="股票代碼列表")
    generated_at: datetime = Field(..., description="生成時間")
    
    class Config:
        json_schema_extra = {
            "example": {
                "selection_id": "selection-001",
                "user_id": "user-001",
                "type": "QUICK",
                "symbols": ["AAPL", "MSFT", "GOOGL"],
                "generated_at": "2024-01-15T10:30:00"
            }
        }


class GenerateSelectionResultOutputDTO(BaseModel):
    """
    生成選股結果輸出 DTO
    
    用於返回生成的選股結果
    """
    selection_result: StockSelectionResultDTO = Field(..., description="選股結果")
    
    class Config:
        json_schema_extra = {
            "example": {
                "selection_result": {
                    "selection_id": "selection-001",
                    "user_id": "user-001",
                    "type": "QUICK",
                    "symbols": ["AAPL", "MSFT", "GOOGL"],
                    "generated_at": "2024-01-15T10:30:00"
                }
            }
        }


