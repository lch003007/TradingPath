"""
strategy_v2_dto.py - 新版策略 DTO（依條件組合）
"""

from typing import Optional, List, Dict
from pydantic import BaseModel, Field


class CreateStrategyInputDTO(BaseModel):
    name: str = Field(..., description="策略名稱")
    buy_condition_group_id: Optional[int] = Field(None, description="買入條件組 ID")
    sell_condition_group_id: Optional[int] = Field(None, description="賣出條件組 ID")


class UpdateStrategyInputDTO(BaseModel):
    id: int = Field(..., gt=0)
    name: str = Field(..., description="策略名稱")
    buy_condition_group_id: Optional[int] = Field(None, description="買入條件組 ID")
    sell_condition_group_id: Optional[int] = Field(None, description="賣出條件組 ID")


class StrategyDTO(BaseModel):
    id: int
    name: str
    buy_condition_group_id: Optional[int] = None
    sell_condition_group_id: Optional[int] = None


class ListStrategiesOutputDTO(BaseModel):
    items: List[StrategyDTO]


class DeleteStrategyOutputDTO(BaseModel):
    success: bool


class EvaluateStrategyInputDTO(BaseModel):
    strategy_id: int = Field(..., gt=0)
    bar: Dict[str, float] = Field(..., description="當前 K 線欄位，如 {'open':..., 'high':..., 'low':..., 'close':..., 'volume':...}")
    indicators: Dict[str, float] = Field(default_factory=dict, description="指標名稱到值的映射，如 {'SMA.60':123.4}")
    trade_last_price: Optional[float] = Field(None, description="上一次交易價格，若條件含 trade.last_trade_price 則需提供")
    trade_position_size: Optional[float] = Field(None, description="當前持倉數量，若條件含 trade.position_size 則需提供")


class EvaluateStrategyOutputDTO(BaseModel):
    decision: str = Field(..., description="BUY/SELL/PASS")
    matched_condition_ids: List[int] = Field(default_factory=list)
    reason: Optional[str] = None


class GetRequiredIndicatorsInputDTO(BaseModel):
    strategy_id: int = Field(..., gt=0)


class GetRequiredIndicatorsOutputDTO(BaseModel):
    indicators: List[str]
    bar_fields: List[str] = Field(default_factory=list, description="表達式中用到的 bar 欄位")
    trade_fields: List[str] = Field(default_factory=list, description="表達式中用到的 trade 欄位")

