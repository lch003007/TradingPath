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
    GetDefaultStockPoolsOutputDTO,
    GetUserStockPoolsOutputDTO,
    UserStockPoolItemDTO,
    AddSymbolToUserStockPoolInputDTO,
    AddSymbolToUserStockPoolOutputDTO,
    GetStockPoolSymbolsInputDTO,
    GetStockPoolSymbolsOutputDTO,
)

from .services.use_cases import (
    GetDefaultStockPoolUseCase,
    CreateUserStockPoolUseCase,
    UpdateUserStockPoolUseCase,
    DeleteUserStockPoolUseCase,
    ProvideStockPoolSnapshotUseCase,
    GetDefaultStockPoolsUseCase,
    GetUserStockPoolsUseCase,
    AddSymbolToUserStockPoolUseCase,
    GetStockPoolSymbolsUseCase,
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
    "GetDefaultStockPoolsOutputDTO",
    "GetUserStockPoolsOutputDTO",
    "UserStockPoolItemDTO",
    "AddSymbolToUserStockPoolInputDTO",
    "AddSymbolToUserStockPoolOutputDTO",
    "GetStockPoolSymbolsInputDTO",
    "GetStockPoolSymbolsOutputDTO",
    # Use Cases
    "GetDefaultStockPoolUseCase",
    "CreateUserStockPoolUseCase",
    "UpdateUserStockPoolUseCase",
    "DeleteUserStockPoolUseCase",
    "ProvideStockPoolSnapshotUseCase",
    "GetDefaultStockPoolsUseCase",
    "GetUserStockPoolsUseCase",
    "AddSymbolToUserStockPoolUseCase",
    "GetStockPoolSymbolsUseCase",
    # Errors
    "StockPoolAppError",
    "StockPoolOperationError",
    "StockPoolNotFoundError",
    "StockPoolValidationError",
]


