"""
rule_side.py - Strategy rule side enum
"""

from enum import Enum


class RuleSide(Enum):
    BUY = "BUY"
    SELL = "SELL"

    @staticmethod
    def from_str(value: str) -> "RuleSide":
        v = value.strip().upper()
        if v not in ("BUY", "SELL"):
            raise ValueError("Rule side must be BUY or SELL")
        return RuleSide(v)

