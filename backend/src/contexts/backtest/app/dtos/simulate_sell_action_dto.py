"""
simulate_sell_action_dto.py - 模擬賣出動作 DTO
定義模擬賣出動作的輸入和輸出 DTO
"""

from pydantic import BaseModel, Field
from src.contexts.backtest.domain.entities.value_objects.order_request import OrderRequest


class SimulateSellActionInputDTO(BaseModel):
    """
    模擬賣出動作輸入 DTO
    
    包含：
    - backtest_id: 回測任務 ID
    - order: 下單請求值物件
    """
    backtest_id: int = Field(..., gt=0, description="回測任務 ID（整數）")
    order: OrderRequest = Field(..., description="下單請求值物件")
    
    class Config:
        json_schema_extra = {
            "example": {
                "backtest_id": "backtest-001",
                "order": {
                    "symbol": "AAPL",
                    "price": 160.0,
                    "quantity": 10.0,
                    "side": "SELL"
                }
            }
        }


class SimulateSellActionOutputDTO(BaseModel):
    """
    模擬賣出動作輸出 DTO
    
    包含：
    - success: 是否成功
    """
    success: bool = Field(..., description="是否成功")
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True
            }
        }

