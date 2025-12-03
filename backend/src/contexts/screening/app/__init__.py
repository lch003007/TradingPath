"""
Screening Application Layer
選股應用層
"""

from .dtos import (
    ExecuteQuickSelectionInputDTO,
    ExecuteQuickSelectionOutputDTO,
    ExecuteStrategyStockSelectionInputDTO,
    ExecuteStrategyStockSelectionOutputDTO,
    ApplyUserStockPoolInputDTO,
    ApplyUserStockPoolOutputDTO,
    GenerateSelectionResultInputDTO,
    GenerateSelectionResultOutputDTO,
    SaveUserSelectionRecordInputDTO,
    SaveUserSelectionRecordOutputDTO,
    GetUserSelectionRecordInputDTO,
    GetUserSelectionRecordOutputDTO,
    GetUserSelectionHistoryInputDTO,
    GetUserSelectionHistoryOutputDTO,
)

from .services.use_cases import (
    ExecuteQuickSelectionUseCase,
    ExecuteStrategyStockSelectionUseCase,
    ApplyUserStockPoolUseCase,
    GenerateSelectionResultUseCase,
    SaveUserSelectionRecordUseCase,
    GetUserSelectionRecordUseCase,
    GetUserSelectionHistoryUseCase,
)

from .errors import (
    ScreeningAppError,
    ScreeningOperationError,
    ScreeningValidationError,
    ScreeningNotFoundError,
)

__all__ = [
    # DTOs
    "ExecuteQuickSelectionInputDTO",
    "ExecuteQuickSelectionOutputDTO",
    "ExecuteStrategyStockSelectionInputDTO",
    "ExecuteStrategyStockSelectionOutputDTO",
    "ApplyUserStockPoolInputDTO",
    "ApplyUserStockPoolOutputDTO",
    "GenerateSelectionResultInputDTO",
    "GenerateSelectionResultOutputDTO",
    "SaveUserSelectionRecordInputDTO",
    "SaveUserSelectionRecordOutputDTO",
    "GetUserSelectionRecordInputDTO",
    "GetUserSelectionRecordOutputDTO",
    "GetUserSelectionHistoryInputDTO",
    "GetUserSelectionHistoryOutputDTO",
    # Use Cases
    "ExecuteQuickSelectionUseCase",
    "ExecuteStrategyStockSelectionUseCase",
    "ApplyUserStockPoolUseCase",
    "GenerateSelectionResultUseCase",
    "SaveUserSelectionRecordUseCase",
    "GetUserSelectionRecordUseCase",
    "GetUserSelectionHistoryUseCase",
    # Errors
    "ScreeningAppError",
    "ScreeningOperationError",
    "ScreeningValidationError",
    "ScreeningNotFoundError",
]
