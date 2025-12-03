"""
StockPool Application Layer
股票池應用層
"""

from .dtos import (
    GetDefaultStockPoolInputDTO,
    GetDefaultStockPoolOutputDTO,
    CreateUserStockPoolInputDTO,
    CreateUserStockPoolOutputDTO,
    UpdateUserStockPoolInputDTO,
    UpdateUserStockPoolOutputDTO,
    DeleteUserStockPoolInputDTO,
    DeleteUserStockPoolOutputDTO,
    ProvideStockPoolSnapshotInputDTO,
    ProvideStockPoolSnapshotOutputDTO,
)

from .services.use_cases import (
    GetDefaultStockPoolUseCase,
    CreateUserStockPoolUseCase,
    UpdateUserStockPoolUseCase,
    DeleteUserStockPoolUseCase,
    ProvideStockPoolSnapshotUseCase,
)

from .errors import (
    StockPoolAppError,
    StockPoolOperationError,
    StockPoolNotFoundError,
    StockPoolValidationError,
)

__all__ = [
    # DTOs
    "GetDefaultStockPoolInputDTO",
    "GetDefaultStockPoolOutputDTO",
    "CreateUserStockPoolInputDTO",
    "CreateUserStockPoolOutputDTO",
    "UpdateUserStockPoolInputDTO",
    "UpdateUserStockPoolOutputDTO",
    "DeleteUserStockPoolInputDTO",
    "DeleteUserStockPoolOutputDTO",
    "ProvideStockPoolSnapshotInputDTO",
    "ProvideStockPoolSnapshotOutputDTO",
    # Use Cases
    "GetDefaultStockPoolUseCase",
    "CreateUserStockPoolUseCase",
    "UpdateUserStockPoolUseCase",
    "DeleteUserStockPoolUseCase",
    "ProvideStockPoolSnapshotUseCase",
    # Errors
    "StockPoolAppError",
    "StockPoolOperationError",
    "StockPoolNotFoundError",
    "StockPoolValidationError",
]


