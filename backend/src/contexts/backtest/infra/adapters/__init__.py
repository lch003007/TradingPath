"""
Backtest Infrastructure Adapters
回測基礎設施層外部服務適配器
"""

from .market_data_adapter import MarketDataAdapter
from .strategy_language_adapter import StrategyLanguageAdapter

__all__ = [
    "MarketDataAdapter",
    "StrategyLanguageAdapter",
]

