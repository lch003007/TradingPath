"""
generate_trade_records_dto.py - 生成交易紀錄 DTO
定義生成交易紀錄的輸入和輸出 DTO
"""

from typing import List
from pydantic import BaseModel, Field
from src.contexts.backtest.domain.entities.trade_record import TradeRecord


class GenerateTradeRecordsInputDTO(BaseModel):
    """
    生成交易紀錄輸入 DTO
    
    包含：
    - backtest_id: 回測任務 ID
    """
    backtest_id: int = Field(..., gt=0, description="回測任務 ID（整數）")
    
    class Config:
        json_schema_extra = {
            "example": {
                "backtest_id": "backtest-001"
            }
        }


class GenerateTradeRecordsOutputDTO(BaseModel):
    """
    生成交易紀錄輸出 DTO
    
    包含：
    - records: 交易紀錄列表
    """
    records: List[TradeRecord] = Field(..., description="交易紀錄列表")
    
    class Config:
        json_schema_extra = {
            "example": {
                "records": [
                    {
                        "backtest_id": "backtest-001",
                        "symbol": "AAPL",
                        "date": "2024-01-15",
                        "action": "BUY",
                        "price": 150.0,
                        "quantity": 10.0,
                        "fee": 5.0
                    }
                ]
            }
        }

