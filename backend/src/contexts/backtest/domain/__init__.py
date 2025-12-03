"""
Backtest Domain Layer
回測領域層
"""

from .entities import (
    BacktestTask,
    PositionSnapshot,
    TradeRecord,
    EquityCurvePoint,
    BacktestResult,
    BacktestHistory,
)
from .entities.value_objects import (
    TradeAction,
    TradeActionEnum,
    OrderRequest,
)
from .repositories import (
    BacktestRepository,
    PositionSnapshotRepository,
    TradeRecordRepository,
    EquityCurveRepository,
    BacktestResultRepository,
    UserCapitalPoolRepository,
    StrategyPositionRepository,
    BacktestHistoryRepository,
)
from .services import (
    MarketDataService,
    StrategyLanguageService,
)
from .errors import (
    BacktestDomainError,
    BacktestExecutionError,
    InsufficientCapitalError,
    InvalidOrderError,
    BacktestTaskError,
    PositionSnapshotError,
    TradeRecordError,
    EquityCurvePointError,
    BacktestResultError,
    BacktestHistoryError,
)

__all__ = [
    # Entities
    "BacktestTask",
    "PositionSnapshot",
    "TradeRecord",
    "EquityCurvePoint",
    "BacktestResult",
    "BacktestHistory",
    # Value Objects
    "TradeAction",
    "TradeActionEnum",
    "OrderRequest",
    # Repositories
    "BacktestRepository",
    "PositionSnapshotRepository",
    "TradeRecordRepository",
    "EquityCurveRepository",
    "BacktestResultRepository",
    "UserCapitalPoolRepository",
    "StrategyPositionRepository",
    "BacktestHistoryRepository",
    # Services
    "MarketDataService",
    "StrategyLanguageService",
    # Errors
    "BacktestDomainError",
    "BacktestExecutionError",
    "InsufficientCapitalError",
    "InvalidOrderError",
    "BacktestTaskError",
    "PositionSnapshotError",
    "TradeRecordError",
    "EquityCurvePointError",
    "BacktestResultError",
    "BacktestHistoryError",
]

