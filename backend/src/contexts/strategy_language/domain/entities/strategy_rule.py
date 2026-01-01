"""
strategy_rule.py - StrategyRule 實體
定義買/賣規則：expression1 operator expression2 + side + price_source
"""

from dataclasses import dataclass
from typing import Optional

from src.contexts.strategy_language.domain.entities.value_objects.rule_side import RuleSide


@dataclass
class StrategyRule:
    id: int
    strategy_id: int
    side: RuleSide
    expression1: str
    operator: str
    expression2: str
    price_source: str = "open"  # open/high/low/close
    order_pct: Optional[float] = None  # 0~1，若為 None 表示全可用資金/全倉
    sell_pct: Optional[float] = None   # 0~1，賣出比例；若 None 則全倉

    @staticmethod
    def create(
        strategy_id: int,
        side: RuleSide,
        expression1: str,
        operator: str,
        expression2: str,
        price_source: str = "open",
        order_pct: Optional[float] = None,
        sell_pct: Optional[float] = None,
        rule_id: Optional[int] = None,
    ) -> "StrategyRule":
        if strategy_id is None or strategy_id <= 0:
            raise ValueError("Strategy id must be a positive integer")
        if not expression1 or not expression1.strip():
            raise ValueError("expression1 cannot be empty")
        if not expression2 or not expression2.strip():
            raise ValueError("expression2 cannot be empty")
        op = operator.strip()
        if op not in (">", ">=", "<", "<=", "="):
            raise ValueError("operator must be one of > >= < <= =")
        ps = (price_source or "open").lower()
        if ps not in ("open", "high", "low", "close"):
            raise ValueError("price_source must be open/high/low/close")
        if order_pct is not None and not (0 < order_pct <= 1):
            raise ValueError("order_pct must be in (0,1]")
        if sell_pct is not None and not (0 < sell_pct <= 1):
            raise ValueError("sell_pct must be in (0,1]")
        if rule_id is None:
            rule_id = 0
        return StrategyRule(
            id=rule_id,
            strategy_id=strategy_id,
            side=RuleSide.from_str(side.value if isinstance(side, RuleSide) else str(side)),
            expression1=expression1.strip(),
            operator=op,
            expression2=expression2.strip(),
            price_source=ps,
            order_pct=order_pct,
            sell_pct=sell_pct,
        )

