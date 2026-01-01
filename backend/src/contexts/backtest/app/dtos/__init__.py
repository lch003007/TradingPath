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

from .query_backtest_results_dto import (
    QueryBacktestResultsInputDTO,
    QueryBacktestResultsOutputDTO,
    BacktestResultItemDTO,
)

from .get_backtest_history_record_dto import (
    GetBacktestHistoryRecordInputDTO,
    GetBacktestHistoryRecordOutputDTO,
)

from .create_backtest_task_dto import (
    CreateBacktestTaskInputDTO,
    CreateBacktestTaskOutputDTO,
    BacktestTaskDTO,
)

from .get_backtest_capital_configs_dto import (
    GetBacktestCapitalConfigsOutputDTO,
    BacktestCapitalConfigItemDTO,
)

from .get_backtest_capital_config_dto import (
    GetBacktestCapitalConfigOutputDTO,
)

from .create_backtest_capital_config_dto import (
    CreateBacktestCapitalConfigInputDTO,
    CreateBacktestCapitalConfigOutputDTO,
)

from .update_backtest_capital_config_dto import (
    UpdateBacktestCapitalConfigInputDTO,
    UpdateBacktestCapitalConfigOutputDTO,
)

from .delete_backtest_capital_config_dto import (
    DeleteBacktestCapitalConfigOutputDTO,
)

from .execute_stock_pool_backtest_dto import (
    ExecuteStockPoolBacktestInputDTO,
    ExecuteStockPoolBacktestOutputDTO,
    StockBacktestResultDTO,
    TradeRecordDTO,
)

from .filter_stocks_by_backtest_dto import (
    FilterStocksByBacktestInputDTO,
    FilterStocksByBacktestOutputDTO,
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
    # QueryBacktestResults
    "QueryBacktestResultsInputDTO",
    "QueryBacktestResultsOutputDTO",
    "BacktestResultItemDTO",
    # GetBacktestHistoryRecord
    "GetBacktestHistoryRecordInputDTO",
    "GetBacktestHistoryRecordOutputDTO",
    # CreateBacktestTask
    "CreateBacktestTaskInputDTO",
    "CreateBacktestTaskOutputDTO",
    "BacktestTaskDTO",
    # GetBacktestCapitalConfigs
    "GetBacktestCapitalConfigsOutputDTO",
    "BacktestCapitalConfigItemDTO",
    # GetBacktestCapitalConfig
    "GetBacktestCapitalConfigOutputDTO",
    # CreateBacktestCapitalConfig
    "CreateBacktestCapitalConfigInputDTO",
    "CreateBacktestCapitalConfigOutputDTO",
    # UpdateBacktestCapitalConfig
    "UpdateBacktestCapitalConfigInputDTO",
    "UpdateBacktestCapitalConfigOutputDTO",
    # DeleteBacktestCapitalConfig
    "DeleteBacktestCapitalConfigOutputDTO",
    # ExecuteStockPoolBacktest
    "ExecuteStockPoolBacktestInputDTO",
    "ExecuteStockPoolBacktestOutputDTO",
    "StockBacktestResultDTO",
    "TradeRecordDTO",
    # FilterStocksByBacktest
    "FilterStocksByBacktestInputDTO",
    "FilterStocksByBacktestOutputDTO",
]
