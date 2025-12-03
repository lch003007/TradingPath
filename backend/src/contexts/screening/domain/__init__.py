"""
Screening Domain Layer
選股領域層
"""

from .entities import (
    UserStockPool,
    StockSelectionResult,
)
from .entities.value_objects import (
    SelectionType,
    QuickSelectionCriteria,
    StrategySelectionCriteria,
    UserStockPoolApplicationPolicy,
)
from .repositories import (
    UserStockPoolRepository,
    StockSelectionResultRepository,
)
from .services import (
    MarketDataService,
    IndicatorEngineService,
    StrategyLanguageService,
    UserStockPoolService,
)
from .errors import (
    ScreeningDomainError,
    StockSelectionError,
    InvalidSelectionCriteriaError,
    UserStockPoolError,
    SelectionInvariantError,
)

__all__ = [
    # Entities
    "UserStockPool",
    "StockSelectionResult",
    # Value Objects
    "SelectionType",
    "QuickSelectionCriteria",
    "StrategySelectionCriteria",
    "UserStockPoolApplicationPolicy",
    # Repositories
    "UserStockPoolRepository",
    "StockSelectionResultRepository",
    # Services
    "MarketDataService",
    "IndicatorEngineService",
    "StrategyLanguageService",
    "UserStockPoolService",
    # Errors
    "ScreeningDomainError",
    "StockSelectionError",
    "InvalidSelectionCriteriaError",
    "UserStockPoolError",
    "SelectionInvariantError",
]
