"""
strategy_rule_dto.py - Strategy Rule DTOs
"""

from pydantic import BaseModel, Field
from typing import Optional, List


class CreateStrategyRuleInputDTO(BaseModel):
    strategy_id: int = Field(..., gt=0)
    side: str = Field(..., description="BUY or SELL")
    expression1: str = Field(..., description="左運算式")
    operator: str = Field(..., description="> >= < <= =")
    expression2: str = Field(..., description="右運算式")
    price_source: str = Field("open", description="open/high/low/close")
    order_pct: Optional[float] = Field(None, gt=0, le=1, description="買入資金比例 (0,1]")
    sell_pct: Optional[float] = Field(None, gt=0, le=1, description="賣出持倉比例 (0,1]")


class UpdateStrategyRuleInputDTO(BaseModel):
    rule_id: int = Field(..., gt=0)
    strategy_id: int = Field(..., gt=0)
    side: str = Field(..., description="BUY or SELL")
    expression1: str = Field(..., description="左運算式")
    operator: str = Field(..., description="> >= < <= =")
    expression2: str = Field(..., description="右運算式")
    price_source: str = Field("open", description="open/high/low/close")
    order_pct: Optional[float] = Field(None, gt=0, le=1, description="買入資金比例 (0,1]")
    sell_pct: Optional[float] = Field(None, gt=0, le=1, description="賣出持倉比例 (0,1]")


class StrategyRuleDTO(BaseModel):
    rule_id: int
    strategy_id: int
    side: str
    expression1: str
    operator: str
    expression2: str
    price_source: str
    order_pct: Optional[float] = None
    sell_pct: Optional[float] = None


class ListStrategyRulesOutputDTO(BaseModel):
    rules: List[StrategyRuleDTO]


class DeleteStrategyRuleInputDTO(BaseModel):
    rule_id: int = Field(..., gt=0)


class DeleteStrategyRuleOutputDTO(BaseModel):
    success: bool

