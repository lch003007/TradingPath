"""
UserPortfolio Application Layer
使用者投資組合應用層
"""

from .dtos import (
    InitializeUserCapitalPoolInputDTO,
    InitializeUserCapitalPoolOutputDTO,
    UpdateCapitalPoolBalanceInputDTO,
    UpdateCapitalPoolBalanceOutputDTO,
    ManageStrategyPositionInputDTO,
    ManageStrategyPositionOutputDTO,
    ProvidePositionSnapshotInputDTO,
    ProvidePositionSnapshotOutputDTO,
)

from .services.use_cases import (
    InitializeUserCapitalPoolUseCase,
    UpdateCapitalPoolBalanceUseCase,
    ManageStrategyPositionUseCase,
    ProvidePositionSnapshotUseCase,
)

from .errors import (
    UserPortfolioAppError,
    UserPortfolioOperationError,
    UserPortfolioNotFoundError,
    UserPortfolioValidationError,
)

__all__ = [
    # DTOs
    "InitializeUserCapitalPoolInputDTO",
    "InitializeUserCapitalPoolOutputDTO",
    "UpdateCapitalPoolBalanceInputDTO",
    "UpdateCapitalPoolBalanceOutputDTO",
    "ManageStrategyPositionInputDTO",
    "ManageStrategyPositionOutputDTO",
    "ProvidePositionSnapshotInputDTO",
    "ProvidePositionSnapshotOutputDTO",
    # Use Cases
    "InitializeUserCapitalPoolUseCase",
    "UpdateCapitalPoolBalanceUseCase",
    "ManageStrategyPositionUseCase",
    "ProvidePositionSnapshotUseCase",
    # Errors
    "UserPortfolioAppError",
    "UserPortfolioOperationError",
    "UserPortfolioNotFoundError",
    "UserPortfolioValidationError",
]


