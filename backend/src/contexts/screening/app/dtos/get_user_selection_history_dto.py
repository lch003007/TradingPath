"""
get_user_selection_history_dto.py - 取得使用者選股歷史 DTO
定義取得使用者選股歷史的輸入輸出資料傳輸物件
"""

from datetime import datetime
from typing import List
from pydantic import BaseModel, Field


class StockSelectionHistoryRecordDTO(BaseModel):
    """
    選股歷史記錄 DTO
    
    用於返回選股歷史記錄的資料結構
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


class GetUserSelectionHistoryInputDTO(BaseModel):
    """
    取得使用者選股歷史輸入 DTO
    
    用於接收取得使用者選股歷史的請求參數
    """
    user_id: str = Field(..., description="使用者 ID")
    
    class Config:
        json_schema_extra = {
            "example": {
                "user_id": "user-001"
            }
        }


class GetUserSelectionHistoryOutputDTO(BaseModel):
    """
    取得使用者選股歷史輸出 DTO
    
    用於返回選股歷史記錄列表（按生成時間排序）
    """
    records: List[StockSelectionHistoryRecordDTO] = Field(..., description="選股歷史記錄列表（按生成時間倒序）")
    
    class Config:
        json_schema_extra = {
            "example": {
                "records": [
                    {
                        "selection_id": "selection-001",
                        "user_id": "user-001",
                        "type": "QUICK",
                        "symbols": ["AAPL", "MSFT", "GOOGL"],
                        "generated_at": "2024-01-15T10:30:00"
                    }
                ]
            }
        }


