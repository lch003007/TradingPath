"""
Backtest Application Layer
回測應用層
"""

from .dtos import (
    ExecuteBarByBarBacktestInputDTO,
    ExecuteBarByBarBacktestOutputDTO,
    SimulateBuyActionInputDTO,
    SimulateBuyActionOutputDTO,
    SimulateSellActionInputDTO,
    SimulateSellActionOutputDTO,
    CalculateDailyPositionStateInputDTO,
    CalculateDailyPositionStateOutputDTO,
    GenerateTradeRecordsInputDTO,
    GenerateTradeRecordsOutputDTO,
    CalculateDrawdownAndWinRateInputDTO,
    CalculateDrawdownAndWinRateOutputDTO,
    GenerateEquityCurveInputDTO,
    GenerateEquityCurveOutputDTO,
    SaveBacktestResultInputDTO,
    SaveBacktestResultOutputDTO,
    SaveBacktestHistoryRecordInputDTO,
    SaveBacktestHistoryRecordOutputDTO,
    GetBacktestHistoryRecordInputDTO,
    GetBacktestHistoryRecordOutputDTO,
)

from .services.use_cases import (
    ExecuteBarByBarBacktestUseCase,
    SimulateBuyActionUseCase,
    SimulateSellActionUseCase,
    CalculateDailyPositionStateUseCase,
    GenerateTradeRecordsUseCase,
    CalculateDrawdownAndWinRateUseCase,
    GenerateEquityCurveUseCase,
    SaveBacktestResultUseCase,
    SaveBacktestHistoryRecordUseCase,
    GetBacktestHistoryRecordUseCase,
)

from .errors import (
    BacktestAppError,
    BacktestOperationError,
    BacktestNotFoundError,
    BacktestValidationError,
)

__all__ = [
    # DTOs
    "ExecuteBarByBarBacktestInputDTO",
    "ExecuteBarByBarBacktestOutputDTO",
    "SimulateBuyActionInputDTO",
    "SimulateBuyActionOutputDTO",
    "SimulateSellActionInputDTO",
    "SimulateSellActionOutputDTO",
    "CalculateDailyPositionStateInputDTO",
    "CalculateDailyPositionStateOutputDTO",
    "GenerateTradeRecordsInputDTO",
    "GenerateTradeRecordsOutputDTO",
    "CalculateDrawdownAndWinRateInputDTO",
    "CalculateDrawdownAndWinRateOutputDTO",
    "GenerateEquityCurveInputDTO",
    "GenerateEquityCurveOutputDTO",
    "SaveBacktestResultInputDTO",
    "SaveBacktestResultOutputDTO",
    "SaveBacktestHistoryRecordInputDTO",
    "SaveBacktestHistoryRecordOutputDTO",
    "GetBacktestHistoryRecordInputDTO",
    "GetBacktestHistoryRecordOutputDTO",
    # Use Cases
    "ExecuteBarByBarBacktestUseCase",
    "SimulateBuyActionUseCase",
    "SimulateSellActionUseCase",
    "CalculateDailyPositionStateUseCase",
    "GenerateTradeRecordsUseCase",
    "CalculateDrawdownAndWinRateUseCase",
    "GenerateEquityCurveUseCase",
    "SaveBacktestResultUseCase",
    "SaveBacktestHistoryRecordUseCase",
    "GetBacktestHistoryRecordUseCase",
    # Errors
    "BacktestAppError",
    "BacktestOperationError",
    "BacktestNotFoundError",
    "BacktestValidationError",
]
