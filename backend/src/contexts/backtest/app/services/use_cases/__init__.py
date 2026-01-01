"""
Backtest Application Use Cases
回測應用層用例服務
"""

from .save_backtest_result_use_case import SaveBacktestResultUseCase
from .save_backtest_history_record_use_case import SaveBacktestHistoryRecordUseCase
from .get_backtest_history_record_use_case import GetBacktestHistoryRecordUseCase
from .generate_trade_records_use_case import GenerateTradeRecordsUseCase
from .calculate_drawdown_and_win_rate_use_case import CalculateDrawdownAndWinRateUseCase
from .generate_equity_curve_use_case import GenerateEquityCurveUseCase
from .calculate_daily_position_state_use_case import CalculateDailyPositionStateUseCase
from .simulate_buy_action_use_case import SimulateBuyActionUseCase
from .simulate_sell_action_use_case import SimulateSellActionUseCase
from .execute_bar_by_bar_backtest_use_case import ExecuteBarByBarBacktestUseCase
from .create_backtest_task_use_case import CreateBacktestTaskUseCase
from .query_backtest_results_use_case import QueryBacktestResultsUseCase
from .get_backtest_capital_configs_use_case import GetBacktestCapitalConfigsUseCase
from .get_backtest_capital_config_use_case import GetBacktestCapitalConfigUseCase
from .create_backtest_capital_config_use_case import CreateBacktestCapitalConfigUseCase
from .update_backtest_capital_config_use_case import UpdateBacktestCapitalConfigUseCase
from .delete_backtest_capital_config_use_case import DeleteBacktestCapitalConfigUseCase
from .execute_stock_pool_backtest_use_case import ExecuteStockPoolBacktestUseCase
from .filter_stocks_by_backtest_use_case import FilterStocksByBacktestUseCase

__all__ = [
    # Use Cases
    "SaveBacktestResultUseCase",
    "SaveBacktestHistoryRecordUseCase",
    "GetBacktestHistoryRecordUseCase",
    "GenerateTradeRecordsUseCase",
    "CalculateDrawdownAndWinRateUseCase",
    "GenerateEquityCurveUseCase",
    "CalculateDailyPositionStateUseCase",
    "SimulateBuyActionUseCase",
    "SimulateSellActionUseCase",
    "ExecuteBarByBarBacktestUseCase",
    "CreateBacktestTaskUseCase",
    "QueryBacktestResultsUseCase",
    "GetBacktestCapitalConfigsUseCase",
    "GetBacktestCapitalConfigUseCase",
    "CreateBacktestCapitalConfigUseCase",
    "UpdateBacktestCapitalConfigUseCase",
    "DeleteBacktestCapitalConfigUseCase",
    "ExecuteStockPoolBacktestUseCase",
    "FilterStocksByBacktestUseCase",
]

