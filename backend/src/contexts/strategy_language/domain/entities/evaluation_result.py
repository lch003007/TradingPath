"""
evaluation_result.py - Strategy 評估結果
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class EvaluationResult:
    decision: str  # BUY / SELL / PASS
    matched_condition_ids: Optional[list] = None
    reason: Optional[str] = None

