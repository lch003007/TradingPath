"""
condition_dto.py - Condition CRUD DTOs
"""

from pydantic import BaseModel, Field
from typing import Optional, List


class CreateConditionInputDTO(BaseModel):
    name: str = Field(..., description="條件名稱（不可為空）")
    left_expression: str = Field(
        ...,
        description="左側運算式，僅允許數值運算與 bar.open/high/low/close/volume、ind.*、trade.last_trade_price (兼容 lastTradePrice)、trade.position_size",
    )
    operator: str = Field(..., description="運算子：GT/GTE/LT/LTE/EQ")
    right_expression: str = Field(
        ...,
        description="右側運算式，僅允許數值運算與 bar.open/high/low/close/volume、ind.*、trade.last_trade_price (兼容 lastTradePrice)、trade.position_size",
    )


class UpdateConditionInputDTO(BaseModel):
    id: int = Field(..., gt=0)
    name: str = Field(..., description="條件名稱（不可為空）")
    left_expression: str = Field(
        ...,
        description="左側運算式，僅允許數值運算與 bar.open/high/low/close/volume、ind.*、trade.last_trade_price (兼容 lastTradePrice)、trade.position_size",
    )
    operator: str = Field(..., description="運算子：GT/GTE/LT/LTE/EQ")
    right_expression: str = Field(
        ...,
        description="右側運算式，僅允許數值運算與 bar.open/high/low/close/volume、ind.*、trade.last_trade_price (兼容 lastTradePrice)、trade.position_size",
    )


class ConditionDTO(BaseModel):
    id: int
    name: str
    left_expression: str
    operator: str
    right_expression: str


class ListConditionsOutputDTO(BaseModel):
    items: List[ConditionDTO]


class DeleteConditionOutputDTO(BaseModel):
    success: bool

