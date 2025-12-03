"""
Backtest Application DTOs
回測應用層資料傳輸物件
"""

from .execute_bar_by_bar_backtest_dto import (
    ExecuteBarByBarBacktestInputDTO,
    ExecuteBarByBarBacktestOutputDTO,
)

from .simulate_buy_action_dto import (
    SimulateBuyActionInputDTO,
    SimulateBuyActionOutputDTO,
)

from .simulate_sell_action_dto import (
    SimulateSellActionInputDTO,
    SimulateSellActionOutputDTO,
)

from .calculate_daily_position_state_dto import (
    CalculateDailyPositionStateInputDTO,
    CalculateDailyPositionStateOutputDTO,
)

from .generate_trade_records_dto import (
    GenerateTradeRecordsInputDTO,
    GenerateTradeRecordsOutputDTO,
)

from .calculate_drawdown_and_win_rate_dto import (
    CalculateDrawdownAndWinRateInputDTO,
    CalculateDrawdownAndWinRateOutputDTO,
)

from .generate_equity_curve_dto import (
    GenerateEquityCurveInputDTO,
    GenerateEquityCurveOutputDTO,
)

from .save_backtest_result_dto import (
    SaveBacktestResultInputDTO,
    SaveBacktestResultOutputDTO,
)

from .save_backtest_history_record_dto import (
    SaveBacktestHistoryRecordInputDTO,
    SaveBacktestHistoryRecordOutputDTO,
)

from .get_backtest_history_record_dto import (
    GetBacktestHistoryRecordInputDTO,
    GetBacktestHistoryRecordOutputDTO,
)

__all__ = [
    # ExecuteBarByBarBacktest
    "ExecuteBarByBarBacktestInputDTO",
    "ExecuteBarByBarBacktestOutputDTO",
    # SimulateBuyAction
    "SimulateBuyActionInputDTO",
    "SimulateBuyActionOutputDTO",
    # SimulateSellAction
    "SimulateSellActionInputDTO",
    "SimulateSellActionOutputDTO",
    # CalculateDailyPositionState
    "CalculateDailyPositionStateInputDTO",
    "CalculateDailyPositionStateOutputDTO",
    # GenerateTradeRecords
    "GenerateTradeRecordsInputDTO",
    "GenerateTradeRecordsOutputDTO",
    # CalculateDrawdownAndWinRate
    "CalculateDrawdownAndWinRateInputDTO",
    "CalculateDrawdownAndWinRateOutputDTO",
    # GenerateEquityCurve
    "GenerateEquityCurveInputDTO",
    "GenerateEquityCurveOutputDTO",
    # SaveBacktestResult
    "SaveBacktestResultInputDTO",
    "SaveBacktestResultOutputDTO",
    # SaveBacktestHistoryRecord
    "SaveBacktestHistoryRecordInputDTO",
    "SaveBacktestHistoryRecordOutputDTO",
    # GetBacktestHistoryRecord
    "GetBacktestHistoryRecordInputDTO",
    "GetBacktestHistoryRecordOutputDTO",
]
