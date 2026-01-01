"""
routes.py - Backtest API Routes
提供 Backtest Context 的 API 端點
"""

import asyncio
from fastapi import APIRouter, Request, Depends, Query
from typing import Optional

from src.contexts.backtest.app import (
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
    CreateBacktestTaskUseCase,
    GetBacktestCapitalConfigsUseCase,
    GetBacktestCapitalConfigUseCase,
    CreateBacktestCapitalConfigUseCase,
    UpdateBacktestCapitalConfigUseCase,
    DeleteBacktestCapitalConfigUseCase,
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
    CreateBacktestTaskInputDTO,
    CreateBacktestTaskOutputDTO,
    GetBacktestCapitalConfigsOutputDTO,
    GetBacktestCapitalConfigOutputDTO,
    CreateBacktestCapitalConfigInputDTO,
    CreateBacktestCapitalConfigOutputDTO,
    UpdateBacktestCapitalConfigInputDTO,
    UpdateBacktestCapitalConfigOutputDTO,
    DeleteBacktestCapitalConfigOutputDTO,
    ExecuteStockPoolBacktestInputDTO,
    ExecuteStockPoolBacktestOutputDTO,
    ExecuteStockPoolBacktestUseCase,
    FilterStocksByBacktestInputDTO,
    FilterStocksByBacktestOutputDTO,
    FilterStocksByBacktestUseCase,
)

# Infra 層 Repository 實作
from src.contexts.backtest.infra.repositories.sql_backtest_repository import SqlBacktestRepository
from src.contexts.backtest.infra.repositories.sql_backtest_capital_config_repository import SqlBacktestCapitalConfigRepository
from src.contexts.backtest.infra.repositories.sql_backtest_result_repository import SqlBacktestResultRepository
from src.contexts.backtest.infra.repositories.sql_backtest_history_repository import SqlBacktestHistoryRepository
from src.contexts.backtest.infra.repositories.sql_trade_record_repository import SqlTradeRecordRepository
from src.contexts.backtest.infra.repositories.sql_equity_curve_repository import SqlEquityCurveRepository
from src.contexts.backtest.infra.repositories.sql_position_snapshot_repository import SqlPositionSnapshotRepository
from src.contexts.backtest.infra.repositories.sql_user_capital_pool_adapter import SqlUserCapitalPoolAdapter
from src.contexts.backtest.infra.repositories.sql_strategy_position_adapter import SqlStrategyPositionAdapter

# Domain 層 Service 介面
from src.contexts.backtest.domain.services.market_data_service import MarketDataService
from src.contexts.backtest.domain.services.strategy_language_service import StrategyLanguageService

# Infra 層 Adapter 實作
from src.contexts.backtest.infra.adapters.market_data_adapter import MarketDataAdapter
from src.contexts.backtest.infra.adapters.strategy_language_adapter import StrategyLanguageAdapter

# Shared API 工具
from src.shared.api.api_wrapper import api_response_with_logging
from src.shared.api.responses import (
    success_response,
    error_response,
    combine_responses,
)
from src.shared.decorators.error_handler import handle_api_errors
from src.core.logger.logger import logger
from .routes_backtest_results import router as results_router


# 創建路由器
router = APIRouter(
    prefix="",
    tags=["回測管理"],
    responses=error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
)
router.include_router(results_router)


# ==================== 依賴注入函數 ====================

def get_backtest_repository() -> SqlBacktestRepository:
    """取得 Backtest Repository 依賴"""
    return SqlBacktestRepository()


def get_backtest_capital_config_repository() -> SqlBacktestCapitalConfigRepository:
    """取得 BacktestCapitalConfig Repository 依賴"""
    return SqlBacktestCapitalConfigRepository()


def get_backtest_result_repository() -> SqlBacktestResultRepository:
    """取得 BacktestResult Repository 依賴"""
    return SqlBacktestResultRepository()


def get_backtest_history_repository() -> SqlBacktestHistoryRepository:
    """取得 BacktestHistory Repository 依賴"""
    return SqlBacktestHistoryRepository()


def get_trade_record_repository() -> SqlTradeRecordRepository:
    """取得 TradeRecord Repository 依賴"""
    return SqlTradeRecordRepository()


def get_equity_curve_repository() -> SqlEquityCurveRepository:
    """取得 EquityCurve Repository 依賴"""
    return SqlEquityCurveRepository()


def get_position_snapshot_repository() -> SqlPositionSnapshotRepository:
    """取得 PositionSnapshot Repository 依賴"""
    return SqlPositionSnapshotRepository()


def get_user_capital_pool_repository() -> SqlUserCapitalPoolAdapter:
    """
    取得 UserCapitalPool Repository 依賴
    
    注意：此方法已無法使用，因為 user_portfolio 中的 capital pool 邏輯已被移除。
    需要更新 backtest 相關 Use Cases 以使用新的 backtest_capital_config。
    
    TODO: 移除或重構此方法以使用 backtest_capital_config
    """
    # 已移除：user_portfolio 中的 capital pool 邏輯
    # from src.contexts.user_portfolio.infra.repositories.sql_user_capital_pool_repository import SqlUserCapitalPoolRepository as UserPortfolioUserCapitalPoolRepository
    # user_portfolio_repository = UserPortfolioUserCapitalPoolRepository()
    # return SqlUserCapitalPoolAdapter(user_portfolio_user_capital_pool_repository=user_portfolio_repository)
    raise NotImplementedError(
        "get_user_capital_pool_repository 已無法使用。"
        "user_portfolio 中的 capital pool 邏輯已被移除。"
        "請更新 backtest 相關 Use Cases 以使用新的 backtest_capital_config。"
    )


def get_strategy_position_repository() -> SqlStrategyPositionAdapter:
    """
    取得 StrategyPosition Repository 依賴
    
    注入 user_portfolio context 的 StrategyPositionRepository
    """
    from src.contexts.user_portfolio.infra.repositories.sql_strategy_position_repository import SqlStrategyPositionRepository as UserPortfolioStrategyPositionRepository
    
    user_portfolio_repository = UserPortfolioStrategyPositionRepository()
    return SqlStrategyPositionAdapter(
        user_portfolio_strategy_position_repository=user_portfolio_repository
    )


def get_market_data_service(
    kline_repository = None,
    stock_repository = None
) -> MarketDataService:
    """
    取得 MarketData Service 依賴
    
    Args:
        kline_repository: K 線儲存庫（從 market_data context 注入）
        stock_repository: 股票儲存庫（從 market_data context 注入）
    """
    # 如果沒有注入，則從 market_data context 取得
    if kline_repository is None:
        from src.contexts.market_data.infra.repositories.kline_repository_impl import SqlKlineRepository
        kline_repository = SqlKlineRepository()
    
    if stock_repository is None:
        from src.contexts.market_data.infra.repositories.stock_repository_impl import SqlStockRepository
        stock_repository = SqlStockRepository()
    
    return MarketDataAdapter(
        kline_repository=kline_repository,
        stock_repository=stock_repository
    )


def get_strategy_language_service(
    calculate_indicator_use_case = None,
    market_data_service: MarketDataService = None,
    strategy_position_repository = None,
    strategy_repository = None,
    condition_repository = None,
    logic_tree_repository = None,
    strategy_rule_repository = None,
) -> StrategyLanguageService:
    """
    取得 StrategyLanguage Service 依賴
    
    Args:
        calculate_indicator_use_case: 計算技術指標 Use Case（從 indicator_engine context 注入）
        market_data_service: 市場資料服務（從 MarketDataService 注入）
        strategy_position_repository: 策略持倉儲存庫（可選）
    """
    # 如果沒有注入，則從對應的 context 取得
    if calculate_indicator_use_case is None:
        from src.contexts.indicator_engine.app.services.use_cases.calculate_technical_indicator_use_case import CalculateTechnicalIndicatorUseCase
        from src.contexts.indicator_engine.infra.repositories.indicator_repository_impl import SqlIndicatorRepository
        from src.contexts.indicator_engine.infra.repositories.indicator_cache_repository_impl import InMemoryIndicatorCacheRepository
        from src.contexts.market_data.infra.repositories.kline_repository_impl import SqlKlineRepository
        
        indicator_repository = SqlIndicatorRepository()
        indicator_cache_repository = InMemoryIndicatorCacheRepository()
        kline_repository = SqlKlineRepository()
        
        calculate_indicator_use_case = CalculateTechnicalIndicatorUseCase(
            indicator_repository=indicator_repository,
            indicator_cache_repository=indicator_cache_repository,
            kline_repository=kline_repository
        )
    
    if market_data_service is None:
        market_data_service = get_market_data_service()
    
    if strategy_repository is None:
        from src.contexts.strategy_language.infra.repositories.strategy_repository_impl import SqlStrategyRepository
        strategy_repository = SqlStrategyRepository()
    if condition_repository is None:
        from src.contexts.strategy_language.infra.repositories.condition_repository_impl import SqlConditionRepository
        condition_repository = SqlConditionRepository()
    if logic_tree_repository is None:
        from src.contexts.strategy_language.infra.repositories.logic_tree_repository_impl import SqlLogicTreeRepository
        logic_tree_repository = SqlLogicTreeRepository()
    if strategy_rule_repository is None:
        from src.contexts.strategy_language.infra.repositories.strategy_rule_repository_impl import SqlStrategyRuleRepository
        strategy_rule_repository = SqlStrategyRuleRepository()
    
    return StrategyLanguageAdapter(
        calculate_indicator_use_case=calculate_indicator_use_case,
        market_data_service=market_data_service,
        strategy_repository=strategy_repository,
        condition_repository=condition_repository,
        logic_tree_repository=logic_tree_repository,
        strategy_position_repository=strategy_position_repository,
        strategy_rule_repository=strategy_rule_repository,
    )


def get_save_backtest_result_use_case(
    backtest_result_repository: SqlBacktestResultRepository = Depends(get_backtest_result_repository)
) -> SaveBacktestResultUseCase:
    """取得 SaveBacktestResultUseCase 依賴"""
    return SaveBacktestResultUseCase(
        backtest_result_repository=backtest_result_repository
    )


def get_save_backtest_history_record_use_case(
    backtest_history_repository: SqlBacktestHistoryRepository = Depends(get_backtest_history_repository)
) -> SaveBacktestHistoryRecordUseCase:
    """取得 SaveBacktestHistoryRecordUseCase 依賴"""
    return SaveBacktestHistoryRecordUseCase(
        backtest_history_repository=backtest_history_repository
    )


def get_get_backtest_history_record_use_case(
    backtest_history_repository: SqlBacktestHistoryRepository = Depends(get_backtest_history_repository)
) -> GetBacktestHistoryRecordUseCase:
    """取得 GetBacktestHistoryRecordUseCase 依賴"""
    return GetBacktestHistoryRecordUseCase(
        backtest_history_repository=backtest_history_repository
    )


def get_generate_trade_records_use_case(
    trade_record_repository: SqlTradeRecordRepository = Depends(get_trade_record_repository)
) -> GenerateTradeRecordsUseCase:
    """取得 GenerateTradeRecordsUseCase 依賴"""
    return GenerateTradeRecordsUseCase(
        trade_record_repository=trade_record_repository
    )


def get_calculate_drawdown_and_win_rate_use_case(
    equity_curve_repository: SqlEquityCurveRepository = Depends(get_equity_curve_repository),
    trade_record_repository: SqlTradeRecordRepository = Depends(get_trade_record_repository)
) -> CalculateDrawdownAndWinRateUseCase:
    """取得 CalculateDrawdownAndWinRateUseCase 依賴"""
    return CalculateDrawdownAndWinRateUseCase(
        equity_curve_repository=equity_curve_repository,
        trade_record_repository=trade_record_repository
    )


def get_generate_equity_curve_use_case(
    position_snapshot_repository: SqlPositionSnapshotRepository = Depends(get_position_snapshot_repository),
    equity_curve_repository: SqlEquityCurveRepository = Depends(get_equity_curve_repository),
    user_capital_pool_repository: SqlUserCapitalPoolAdapter = Depends(get_user_capital_pool_repository),
    market_data_service: MarketDataService = Depends(get_market_data_service)
) -> GenerateEquityCurveUseCase:
    """取得 GenerateEquityCurveUseCase 依賴"""
    return GenerateEquityCurveUseCase(
        position_snapshot_repository=position_snapshot_repository,
        equity_curve_repository=equity_curve_repository,
        user_capital_pool_repository=user_capital_pool_repository,
        market_data_service=market_data_service
    )


def get_calculate_daily_position_state_use_case(
    strategy_position_repository: SqlStrategyPositionAdapter = Depends(get_strategy_position_repository),
    position_snapshot_repository: SqlPositionSnapshotRepository = Depends(get_position_snapshot_repository),
    market_data_service: MarketDataService = Depends(get_market_data_service)
) -> CalculateDailyPositionStateUseCase:
    """取得 CalculateDailyPositionStateUseCase 依賴"""
    return CalculateDailyPositionStateUseCase(
        strategy_position_repository=strategy_position_repository,
        position_snapshot_repository=position_snapshot_repository,
        market_data_service=market_data_service
    )


def get_simulate_buy_action_use_case(
    user_capital_pool_repository: SqlUserCapitalPoolAdapter = Depends(get_user_capital_pool_repository),
    strategy_position_repository: SqlStrategyPositionAdapter = Depends(get_strategy_position_repository),
    trade_record_repository: SqlTradeRecordRepository = Depends(get_trade_record_repository),
    market_data_service: MarketDataService = Depends(get_market_data_service)
) -> SimulateBuyActionUseCase:
    """取得 SimulateBuyActionUseCase 依賴"""
    return SimulateBuyActionUseCase(
        user_capital_pool_repository=user_capital_pool_repository,
        strategy_position_repository=strategy_position_repository,
        trade_record_repository=trade_record_repository,
        market_data_service=market_data_service
    )


def get_simulate_sell_action_use_case(
    user_capital_pool_repository: SqlUserCapitalPoolAdapter = Depends(get_user_capital_pool_repository),
    strategy_position_repository: SqlStrategyPositionAdapter = Depends(get_strategy_position_repository),
    trade_record_repository: SqlTradeRecordRepository = Depends(get_trade_record_repository),
    market_data_service: MarketDataService = Depends(get_market_data_service)
) -> SimulateSellActionUseCase:
    """取得 SimulateSellActionUseCase 依賴"""
    return SimulateSellActionUseCase(
        user_capital_pool_repository=user_capital_pool_repository,
        strategy_position_repository=strategy_position_repository,
        trade_record_repository=trade_record_repository,
        market_data_service=market_data_service
    )


def get_execute_bar_by_bar_backtest_use_case(
    backtest_repository: SqlBacktestRepository = Depends(get_backtest_repository),
    user_capital_pool_repository: SqlUserCapitalPoolAdapter = Depends(get_user_capital_pool_repository),
    strategy_position_repository: SqlStrategyPositionAdapter = Depends(get_strategy_position_repository),
    market_data_service: MarketDataService = Depends(get_market_data_service),
    strategy_language_service: StrategyLanguageService = Depends(lambda sp_repo=Depends(get_strategy_position_repository): get_strategy_language_service(strategy_position_repository=sp_repo)),
    simulate_buy_action_use_case: SimulateBuyActionUseCase = Depends(get_simulate_buy_action_use_case),
    simulate_sell_action_use_case: SimulateSellActionUseCase = Depends(get_simulate_sell_action_use_case),
    calculate_daily_position_state_use_case: CalculateDailyPositionStateUseCase = Depends(get_calculate_daily_position_state_use_case),
    generate_equity_curve_use_case: GenerateEquityCurveUseCase = Depends(get_generate_equity_curve_use_case),
    calculate_drawdown_and_win_rate_use_case: CalculateDrawdownAndWinRateUseCase = Depends(get_calculate_drawdown_and_win_rate_use_case),
    save_backtest_result_use_case: SaveBacktestResultUseCase = Depends(get_save_backtest_result_use_case),
    equity_curve_repository = Depends(get_equity_curve_repository),
    trade_record_repository: SqlTradeRecordRepository = Depends(get_trade_record_repository),
    position_snapshot_repository: SqlPositionSnapshotRepository = Depends(get_position_snapshot_repository),
) -> ExecuteBarByBarBacktestUseCase:
    """取得 ExecuteBarByBarBacktestUseCase 依賴"""
    return ExecuteBarByBarBacktestUseCase(
        backtest_repository=backtest_repository,
        user_capital_pool_repository=user_capital_pool_repository,
        strategy_position_repository=strategy_position_repository,
        market_data_service=market_data_service,
        strategy_language_service=strategy_language_service,
        simulate_buy_action_use_case=simulate_buy_action_use_case,
        simulate_sell_action_use_case=simulate_sell_action_use_case,
        calculate_daily_position_state_use_case=calculate_daily_position_state_use_case,
        generate_equity_curve_use_case=generate_equity_curve_use_case,
        calculate_drawdown_and_win_rate_use_case=calculate_drawdown_and_win_rate_use_case,
        save_backtest_result_use_case=save_backtest_result_use_case,
        equity_curve_repository=equity_curve_repository,
        trade_record_repository=trade_record_repository,
        position_snapshot_repository=position_snapshot_repository,
    )


def get_create_backtest_task_use_case(
    backtest_repository: SqlBacktestRepository = Depends(get_backtest_repository)
) -> CreateBacktestTaskUseCase:
    """取得 CreateBacktestTaskUseCase 依賴"""
    return CreateBacktestTaskUseCase(
        backtest_repository=backtest_repository
    )


def get_get_backtest_capital_configs_use_case(
    backtest_capital_config_repository: SqlBacktestCapitalConfigRepository = Depends(get_backtest_capital_config_repository)
) -> GetBacktestCapitalConfigsUseCase:
    """取得 GetBacktestCapitalConfigsUseCase 依賴"""
    return GetBacktestCapitalConfigsUseCase(
        backtest_capital_config_repository=backtest_capital_config_repository
    )


def get_get_backtest_capital_config_use_case(
    backtest_capital_config_repository: SqlBacktestCapitalConfigRepository = Depends(get_backtest_capital_config_repository)
) -> GetBacktestCapitalConfigUseCase:
    """取得 GetBacktestCapitalConfigUseCase 依賴"""
    return GetBacktestCapitalConfigUseCase(
        backtest_capital_config_repository=backtest_capital_config_repository
    )


def get_create_backtest_capital_config_use_case(
    backtest_capital_config_repository: SqlBacktestCapitalConfigRepository = Depends(get_backtest_capital_config_repository)
) -> CreateBacktestCapitalConfigUseCase:
    """取得 CreateBacktestCapitalConfigUseCase 依賴"""
    return CreateBacktestCapitalConfigUseCase(
        backtest_capital_config_repository=backtest_capital_config_repository
    )


def get_update_backtest_capital_config_use_case(
    backtest_capital_config_repository: SqlBacktestCapitalConfigRepository = Depends(get_backtest_capital_config_repository)
) -> UpdateBacktestCapitalConfigUseCase:
    """取得 UpdateBacktestCapitalConfigUseCase 依賴"""
    return UpdateBacktestCapitalConfigUseCase(
        backtest_capital_config_repository=backtest_capital_config_repository
    )


def get_delete_backtest_capital_config_use_case(
    backtest_capital_config_repository: SqlBacktestCapitalConfigRepository = Depends(get_backtest_capital_config_repository)
) -> DeleteBacktestCapitalConfigUseCase:
    """取得 DeleteBacktestCapitalConfigUseCase 依賴"""
    return DeleteBacktestCapitalConfigUseCase(
        backtest_capital_config_repository=backtest_capital_config_repository
    )


def get_calculate_indicator_use_case():
    """取得 CalculateTechnicalIndicatorUseCase 依賴"""
    from src.contexts.indicator_engine.app.services.use_cases.calculate_technical_indicator_use_case import CalculateTechnicalIndicatorUseCase
    from src.contexts.indicator_engine.infra.repositories.indicator_repository_impl import SqlIndicatorRepository
    from src.contexts.indicator_engine.infra.repositories.indicator_cache_repository_impl import InMemoryIndicatorCacheRepository
    from src.contexts.market_data.infra.repositories.kline_repository_impl import SqlKlineRepository
    
    indicator_repository = SqlIndicatorRepository()
    indicator_cache_repository = InMemoryIndicatorCacheRepository()
    kline_repository = SqlKlineRepository()
    
    return CalculateTechnicalIndicatorUseCase(
        indicator_repository=indicator_repository,
        indicator_cache_repository=indicator_cache_repository,
        kline_repository=kline_repository
    )


def get_get_required_indicators_use_case():
    """取得 GetRequiredIndicatorsUseCase 依賴"""
    from src.contexts.strategy_language.app.services.use_cases.get_required_indicators_use_case import GetRequiredIndicatorsUseCase
    from src.contexts.strategy_language.infra.repositories.strategy_repository_impl import SqlStrategyRepository
    from src.contexts.strategy_language.infra.repositories.condition_group_repository_impl import SqlConditionGroupRepository
    from src.contexts.strategy_language.infra.repositories.condition_repository_v2_impl import SqlConditionRepositoryV2
    
    strategy_repository = SqlStrategyRepository()
    condition_group_repository = SqlConditionGroupRepository()
    condition_repository = SqlConditionRepositoryV2()
    
    return GetRequiredIndicatorsUseCase(
        strategy_repository=strategy_repository,
        condition_group_repository=condition_group_repository,
        condition_repository=condition_repository
    )


def get_evaluate_strategy_v2_use_case():
    """取得 EvaluateStrategyV2UseCase 依賴"""
    from src.contexts.strategy_language.app.services.use_cases.evaluate_strategy_v2_use_case import EvaluateStrategyV2UseCase
    from src.contexts.strategy_language.infra.repositories.strategy_repository_impl import SqlStrategyRepository
    from src.contexts.strategy_language.infra.repositories.condition_group_repository_impl import SqlConditionGroupRepository
    from src.contexts.strategy_language.infra.repositories.condition_repository_v2_impl import SqlConditionRepositoryV2
    
    strategy_repository = SqlStrategyRepository()
    condition_group_repository = SqlConditionGroupRepository()
    condition_repository = SqlConditionRepositoryV2()
    
    return EvaluateStrategyV2UseCase(
        strategy_repository=strategy_repository,
        condition_group_repository=condition_group_repository,
        condition_repository=condition_repository
    )


def get_get_stock_pool_symbols_use_case():
    """取得 GetStockPoolSymbolsUseCase 依賴"""
    from src.contexts.stock_pool.infra.repositories.default_stock_pool_repository_impl import SqlDefaultStockPoolRepository
    from src.contexts.stock_pool.infra.repositories.user_stock_pool_repository_impl import SqlUserStockPoolRepository
    from src.contexts.stock_pool.app.services.use_cases.get_stock_pool_symbols_use_case import GetStockPoolSymbolsUseCase
    
    default_stock_pool_repository = SqlDefaultStockPoolRepository()
    user_stock_pool_repository = SqlUserStockPoolRepository()
    
    return GetStockPoolSymbolsUseCase(
        default_stock_pool_repository=default_stock_pool_repository,
        user_stock_pool_repository=user_stock_pool_repository
    )


def get_execute_stock_pool_backtest_use_case(
    capital_config_repository: SqlBacktestCapitalConfigRepository = Depends(get_backtest_capital_config_repository),
    market_data_service: MarketDataService = Depends(get_market_data_service),
) -> ExecuteStockPoolBacktestUseCase:
    """取得 ExecuteStockPoolBacktestUseCase 依賴"""
    get_stock_pool_symbols_use_case = get_get_stock_pool_symbols_use_case()
    get_required_indicators_use_case = get_get_required_indicators_use_case()
    evaluate_strategy_use_case = get_evaluate_strategy_v2_use_case()
    calculate_indicator_use_case = get_calculate_indicator_use_case()
    
    return ExecuteStockPoolBacktestUseCase(
        capital_config_repository=capital_config_repository,
        market_data_service=market_data_service,
        get_stock_pool_symbols_use_case=get_stock_pool_symbols_use_case,
        get_required_indicators_use_case=get_required_indicators_use_case,
        evaluate_strategy_use_case=evaluate_strategy_use_case,
        calculate_indicator_use_case=calculate_indicator_use_case,
    )


def get_filter_stocks_by_backtest_use_case(
    capital_config_repository: SqlBacktestCapitalConfigRepository = Depends(get_backtest_capital_config_repository),
    market_data_service: MarketDataService = Depends(get_market_data_service),
    execute_stock_pool_backtest_use_case: ExecuteStockPoolBacktestUseCase = Depends(get_execute_stock_pool_backtest_use_case),
) -> FilterStocksByBacktestUseCase:
    """取得 FilterStocksByBacktestUseCase 依賴"""
    get_stock_pool_symbols_use_case = get_get_stock_pool_symbols_use_case()
    
    return FilterStocksByBacktestUseCase(
        capital_config_repository=capital_config_repository,
        market_data_service=market_data_service,
        execute_stock_pool_backtest_use_case=execute_stock_pool_backtest_use_case,
        get_stock_pool_symbols_use_case=get_stock_pool_symbols_use_case,
    )


# ==================== API 端點 ====================

@router.post(
    "/backtests/tasks",
    summary="創建回測任務",
    description="創建一個新的回測任務，包含策略 ID、資金池 ID、回測日期範圍等資訊",
    response_description="創建成功後返回回測任務資訊",
    responses=combine_responses(
        success_response(
            {
                "backtest_task": {
                    "backtest_id": 1,
                    "strategy_id": 1,
                    "user_capital_pool_id": 1,
                    "start_date": "2024-01-01",
                    "end_date": "2024-12-31"
                }
            },
            "創建成功"
        ),
        error_response(422, "BacktestValidationError", "Invalid backtest task parameters", "回測任務參數驗證失敗"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
    )
)
@handle_api_errors
async def create_backtest_task(
    request: Request,
    input_dto: CreateBacktestTaskInputDTO,
    use_case: CreateBacktestTaskUseCase = Depends(get_create_backtest_task_use_case)
):
    """
    創建回測任務
    
    創建一個新的回測任務。系統會驗證輸入參數的有效性，並在成功後返回創建的回測任務資訊。
    
    請求參數：
    - **strategy_id**: 策略 ID（必填，例如 1）
    - **user_capital_pool_id**: 使用者資金池 ID（必填，例如 1）
    - **start_date**: 回測開始日期（必填，格式：YYYY-MM-DD，例如 "2024-01-01"）
    - **end_date**: 回測結束日期（必填，格式：YYYY-MM-DD，例如 "2024-12-31"）
    - **backtest_id**: 回測任務 ID（可選，如果不提供則由系統自動生成）
    
    回應資料：
    - **backtest_task**: 回測任務資訊
      - **backtest_id**: 回測任務 ID
      - **strategy_id**: 策略 ID
      - **user_capital_pool_id**: 使用者資金池 ID
      - **start_date**: 回測開始日期
      - **end_date**: 回測結束日期
    """
    logger.api_info("POST", "/backtests/tasks")
    
    # 將同步操作放到線程池執行，避免阻塞事件循環
    # 注意：asyncio.to_thread() 使用事件循環管理的線程池，會在事件循環關閉時自動清理
    result = await asyncio.to_thread(use_case.execute, input_dto)
    
    # 使用 API 回應包裝器
    return api_response_with_logging(result.model_dump(), request)


@router.post(
    "/backtests/execution-jobs",
    summary="執行逐K回測",
    description="執行指定回測任務的逐K回測，依日期範圍逐日對每個股票評估策略訊號並執行交易模擬",
    response_description="執行成功後返回成功狀態",
    responses=combine_responses(
        success_response(
            {
                "success": True
            },
            "執行成功"
        ),
        error_response(404, "BacktestNotFoundError", "Backtest task not found", "回測任務不存在"),
        error_response(422, "BacktestValidationError", "Invalid backtest parameters", "回測參數驗證失敗"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
    )
)
@handle_api_errors
async def execute_bar_by_bar_backtest(
    request: Request,
    input_dto: ExecuteBarByBarBacktestInputDTO,
    use_case: ExecuteBarByBarBacktestUseCase = Depends(get_execute_bar_by_bar_backtest_use_case)
):
    """
    執行逐K回測
    
    執行指定回測任務的逐K回測。系統會依日期範圍逐日對每個股票評估策略訊號，並根據訊號執行買入或賣出動作。
    
    執行流程：
    1. 讀取 BacktestTask
    2. 依需求取得 symbols：可來自 MarketDataService.getUniverse() 或外部選股結果
    3. 初始化 UserCapitalPool 與 StrategyPosition
    4. 逐日對每個 symbol 呼叫 StrategyLanguageService.evaluate(strategyId, symbol, date)
    5. 若 evaluate 回傳 buy/sell 訊號 → 呼叫 SimulateBuyAction 或 SimulateSellAction
    6. 生成 PositionSnapshot
    7. 生成 EquityCurvePoint
    8. 計算 BacktestResult
    
    請求參數：
    - **backtest_id**: 回測任務 ID（必填，例如 1）
    
    回應資料：
    - **success**: 是否成功（bool）
    """
    logger.api_info("POST", "/backtests/execution-jobs")
    
    # 將同步操作放到線程池執行，避免阻塞事件循環
    # 注意：asyncio.to_thread() 使用事件循環管理的線程池，會在事件循環關閉時自動清理
    result = await asyncio.to_thread(use_case.execute, input_dto)
    
    # 使用 API 回應包裝器
    return api_response_with_logging(result.model_dump(), request)


@router.post(
    "/trade-simulation/buy-jobs",
    summary="模擬買入動作",
    description="模擬執行買入動作，包括資金檢查、資金池更新、持倉更新和交易紀錄寫入",
    response_description="模擬成功後返回成功狀態",
    responses=combine_responses(
        success_response(
            {
                "success": True
            },
            "模擬成功"
        ),
        error_response(422, "BacktestValidationError", "Invalid buy action data", "買入動作資料驗證失敗"),
        error_response(422, "BacktestOperationError", "Insufficient capital", "資金不足"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
    )
)
@handle_api_errors
async def simulate_buy_action(
    request: Request,
    input_dto: SimulateBuyActionInputDTO,
    use_case: SimulateBuyActionUseCase = Depends(get_simulate_buy_action_use_case)
):
    """
    模擬買入動作
    
    模擬執行買入動作，包括資金檢查、資金池更新、持倉更新和交易紀錄寫入。
    
    執行流程：
    1. 以 MarketDataService.getPrice(symbol, date) 取得當下價格
    2. 讀取 UserCapitalPool
    3. 檢查資金是否足夠
    4. 更新 UserCapitalPool
    5. 更新 StrategyPosition
    6. 寫入 TradeRecord (price 為 MarketDataService 取得的價格)
    
    請求參數：
    - **backtest_id**: 回測任務 ID（必填，例如 1）
    - **order**: 下單請求值物件（必填）
      - **symbol**: 股票代碼（必填，例如 "AAPL"）
      - **price**: 股票價格（必填，必須大於 0，例如 150.0）
      - **quantity**: 數量（必填，必須大於 0，例如 10.0）
      - **side**: 交易方向（必填，"BUY"）
    
    回應資料：
    - **success**: 是否成功（bool）
    """
    logger.api_info("POST", "/trade-simulation/buy-jobs")
    
    # 呼叫 Use Case
    result = use_case.execute(input_dto)
    
    # 使用 API 回應包裝器
    return api_response_with_logging(result.model_dump(), request)


@router.post(
    "/trade-simulation/sell-jobs",
    summary="模擬賣出動作",
    description="模擬執行賣出動作，包括持倉檢查、損益計算、資金池更新、持倉更新和交易紀錄寫入",
    response_description="模擬成功後返回成功狀態",
    responses=combine_responses(
        success_response(
            {
                "success": True
            },
            "模擬成功"
        ),
        error_response(422, "BacktestValidationError", "Invalid sell action data", "賣出動作資料驗證失敗"),
        error_response(422, "BacktestOperationError", "Insufficient position", "持倉不足"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
    )
)
@handle_api_errors
async def simulate_sell_action(
    request: Request,
    input_dto: SimulateSellActionInputDTO,
    use_case: SimulateSellActionUseCase = Depends(get_simulate_sell_action_use_case)
):
    """
    模擬賣出動作
    
    模擬執行賣出動作，包括持倉檢查、損益計算、資金池更新、持倉更新和交易紀錄寫入。
    
    執行流程：
    1. 以 MarketDataService.getPrice(symbol, date) 取得當下價格
    2. 讀取 StrategyPosition
    3. 確認持倉足夠
    4. 計算損益並更新 UserCapitalPool
    5. 更新 StrategyPosition
    6. 寫入 TradeRecord (price 為 MarketDataService 取得的價格)
    
    請求參數：
    - **backtest_id**: 回測任務 ID（必填，例如 1）
    - **order**: 下單請求值物件（必填）
      - **symbol**: 股票代碼（必填，例如 "AAPL"）
      - **price**: 股票價格（必填，必須大於 0，例如 160.0）
      - **quantity**: 數量（必填，必須大於 0，例如 10.0）
      - **side**: 交易方向（必填，"SELL"）
    
    回應資料：
    - **success**: 是否成功（bool）
    """
    logger.api_info("POST", "/trade-simulation/sell-jobs")
    
    # 呼叫 Use Case
    result = use_case.execute(input_dto)
    
    # 使用 API 回應包裝器
    return api_response_with_logging(result.model_dump(), request)


@router.get(
    "/positions/daily-states",
    summary="計算每日持倉狀態",
    description="計算指定回測任務、股票和日期的每日持倉狀態，包括持倉數量、平均成本和市值",
    response_description="計算成功後返回持倉快照",
    responses=combine_responses(
        success_response(
            {
                "state": {
                    "backtest_id": "backtest-001",
                    "symbol": "AAPL",
                    "date": "2024-01-15",
                    "quantity": 100.0,
                    "avg_price": 150.0,
                    "value": 15000.0
                }
            },
            "計算成功"
        ),
        error_response(422, "BacktestValidationError", "Invalid position state parameters", "持倉狀態參數驗證失敗"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
    )
)
@handle_api_errors
async def calculate_daily_position_state(
    request: Request,
    backtest_id: int = Query(..., gt=0, description="回測任務 ID（整數）", example=1),
    symbol: str = Query(..., description="股票代碼", example="AAPL"),
    date: str = Query(..., description="日期", example="2024-01-15"),
    use_case: CalculateDailyPositionStateUseCase = Depends(get_calculate_daily_position_state_use_case)
):
    """
    計算每日持倉狀態
    
    計算指定回測任務、股票和日期的每日持倉狀態，包括持倉數量、平均成本和市值。
    
    執行流程：
    1. 讀取 StrategyPosition
    2. 讀取 MarketDataService.getPrice 取得市值
    3. 生成 PositionSnapshot
    
    查詢參數：
    - **backtest_id**: 回測任務 ID（必填，例如 1）
    - **symbol**: 股票代碼（必填，例如 "AAPL"）
    - **date**: 日期（必填，格式：YYYY-MM-DD，例如 "2024-01-15"）
    
    回應資料：
    - **state**: 持倉快照實體
      - **backtest_id**: 回測任務 ID
      - **symbol**: 股票代碼
      - **date**: 日期
      - **quantity**: 持倉數量
      - **avg_price**: 平均成本價
      - **value**: 持倉市值
    """
    from datetime import datetime
    
    logger.api_info("GET", "/positions/daily-states")
    
    # 將字串日期轉換為 date 物件
    date_obj = datetime.strptime(date, "%Y-%m-%d").date()
    
    # 建立 Input DTO
    input_dto = CalculateDailyPositionStateInputDTO(
        backtest_id=backtest_id,
        symbol=symbol,
        date=date_obj
    )
    
    # 呼叫 Use Case
    result = use_case.execute(input_dto)
    
    # 使用 API 回應包裝器
    return api_response_with_logging(result.model_dump(), request)


@router.get(
    "/trades/records",
    summary="生成交易紀錄",
    description="取得指定回測任務的所有交易紀錄，依日期排序",
    response_description="取得成功後返回交易紀錄列表",
    responses=combine_responses(
        success_response(
            {
                "records": [
                    {
                        "backtest_id": "backtest-001",
                        "symbol": "AAPL",
                        "date": "2024-01-15",
                        "action": "BUY",
                        "price": 150.0,
                        "quantity": 10.0,
                        "fee": 5.0
                    }
                ]
            },
            "取得成功"
        ),
        error_response(422, "BacktestValidationError", "Invalid query parameters", "查詢參數驗證失敗"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
    )
)
@handle_api_errors
async def generate_trade_records(
    request: Request,
    backtest_id: int = Query(..., gt=0, description="回測任務 ID（整數）", example=1),
    use_case: GenerateTradeRecordsUseCase = Depends(get_generate_trade_records_use_case)
):
    """
    生成交易紀錄
    
    取得指定回測任務的所有交易紀錄，依日期排序。
    
    執行流程：
    1. 取得全部 TradeRecord
    2. 依日期排序
    
    查詢參數：
    - **backtest_id**: 回測任務 ID（必填，例如 1）
    
    回應資料：
    - **records**: 交易紀錄列表
      - **backtest_id**: 回測任務 ID
      - **symbol**: 股票代碼
      - **date**: 日期
      - **action**: 交易動作（"BUY" 或 "SELL"）
      - **price**: 交易價格
      - **quantity**: 交易數量
      - **fee**: 手續費
    """
    logger.api_info("GET", "/trades/records")
    
    # 建立 Input DTO
    input_dto = GenerateTradeRecordsInputDTO(backtest_id=backtest_id)
    
    # 呼叫 Use Case
    result = use_case.execute(input_dto)
    
    # 使用 API 回應包裝器
    return api_response_with_logging(result.model_dump(), request)


@router.get(
    "/backtests/statistics",
    summary="計算回撤與勝率",
    description="計算指定回測任務的最大回撤和勝率",
    response_description="計算成功後返回回撤與勝率",
    responses=combine_responses(
        success_response(
            {
                "win_rate": 0.6,
                "max_drawdown": 0.1
            },
            "計算成功"
        ),
        error_response(422, "BacktestValidationError", "Invalid query parameters", "查詢參數驗證失敗"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
    )
)
@handle_api_errors
async def calculate_drawdown_and_win_rate(
    request: Request,
    backtest_id: int = Query(..., gt=0, description="回測任務 ID（整數）", example=1),
    use_case: CalculateDrawdownAndWinRateUseCase = Depends(get_calculate_drawdown_and_win_rate_use_case)
):
    """
    計算回撤與勝率
    
    計算指定回測任務的最大回撤和勝率。
    
    執行流程：
    1. 讀取 EquityCurvePoint
    2. 計算 maxDrawdown
    3. 計算 winRate
    
    查詢參數：
    - **backtest_id**: 回測任務 ID（必填，例如 1）
    
    回應資料：
    - **win_rate**: 勝率（float，0.0 到 1.0 之間）
    - **max_drawdown**: 最大回撤（float，>= 0）
    """
    logger.api_info("GET", "/backtests/statistics")
    
    # 建立 Input DTO
    input_dto = CalculateDrawdownAndWinRateInputDTO(backtest_id=backtest_id)
    
    # 呼叫 Use Case
    result = use_case.execute(input_dto)
    
    # 使用 API 回應包裝器
    return api_response_with_logging(result.model_dump(), request)


@router.post(
    "/equity-curves/jobs",
    summary="生成資金曲線",
    description="生成指定回測任務的資金曲線，計算每日 equity（現金 + 全持倉市值）",
    response_description="生成成功後返回成功狀態",
    responses=combine_responses(
        success_response(
            {
                "success": True
            },
            "生成成功"
        ),
        error_response(422, "BacktestValidationError", "Invalid query parameters", "查詢參數驗證失敗"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
    )
)
@handle_api_errors
async def generate_equity_curve(
    request: Request,
    input_dto: GenerateEquityCurveInputDTO,
    use_case: GenerateEquityCurveUseCase = Depends(get_generate_equity_curve_use_case)
):
    """
    生成資金曲線
    
    生成指定回測任務的資金曲線，計算每日 equity（現金 + 全持倉市值）。
    
    執行流程：
    1. 讀取 PositionSnapshot
    2. 讀取 UserCapitalPool
    3. 計算每日 equity = 現金 + 全持倉市值
    4. 寫入 EquityCurvePoint
    
    請求參數：
    - **backtest_id**: 回測任務 ID（必填，例如 1）
    
    回應資料：
    - **success**: 是否成功（bool）
    """
    logger.api_info("POST", "/equity-curves/jobs")
    
    # 呼叫 Use Case
    result = use_case.execute(input_dto)
    
    # 使用 API 回應包裝器
    return api_response_with_logging(result.model_dump(), request)


@router.post(
    "/backtests/results",
    summary="儲存回測結果",
    description="儲存回測結果，包括勝率、最大回撤和總報酬率",
    response_description="儲存成功後返回成功狀態",
    responses=combine_responses(
        success_response(
            {
                "success": True
            },
            "儲存成功"
        ),
        error_response(422, "BacktestValidationError", "Invalid backtest result data", "回測結果資料驗證失敗"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
    )
)
@handle_api_errors
async def save_backtest_result(
    request: Request,
    input_dto: SaveBacktestResultInputDTO,
    use_case: SaveBacktestResultUseCase = Depends(get_save_backtest_result_use_case)
):
    """
    儲存回測結果
    
    儲存回測結果，包括勝率、最大回撤和總報酬率。
    
    執行流程：
    1. 整合 winRate、maxDrawdown、totalReturn
    2. 寫入 BacktestResult
    
    請求參數：
    - **backtest_id**: 回測任務 ID（必填，例如 1）
    - **win_rate**: 勝率（必填，0.0 到 1.0 之間，例如 0.6）
    - **max_drawdown**: 最大回撤（必填，>= 0，例如 0.1）
    - **total_return**: 總報酬率（必填，例如 0.15）
    
    回應資料：
    - **success**: 是否成功（bool）
    """
    logger.api_info("POST", "/backtests/results")
    
    # 呼叫 Use Case
    result = use_case.execute(input_dto)
    
    # 使用 API 回應包裝器
    return api_response_with_logging(result.model_dump(), request)


@router.post(
    "/backtests/histories",
    summary="儲存回測歷史紀錄",
    description="儲存回測歷史紀錄，包含使用者 ID、策略 ID、回測任務 ID 和回測摘要",
    response_description="儲存成功後返回回測紀錄 ID",
    responses=combine_responses(
        success_response(
            {
                "backtest_record_id": 1,
                "success": True
            },
            "儲存成功"
        ),
        error_response(422, "BacktestValidationError", "Invalid backtest history data", "回測歷史紀錄資料驗證失敗"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
    )
)
@handle_api_errors
async def save_backtest_history_record(
    request: Request,
    input_dto: SaveBacktestHistoryRecordInputDTO,
    use_case: SaveBacktestHistoryRecordUseCase = Depends(get_save_backtest_history_record_use_case)
):
    """
    儲存回測歷史紀錄
    
    儲存回測歷史紀錄，包含使用者 ID、策略 ID、回測任務 ID 和回測摘要。
    
    執行流程：
    1. 建立 BacktestHistory
    2. 寫入 BacktestHistoryRepository
    
    請求參數：
    - **user_id**: 使用者 ID（必填，例如 "user-001"）
    - **strategy_id**: 策略 ID（必填，例如 "strategy-001"）
    - **backtest_id**: 回測任務 ID（必填，例如 1）
    - **summary**: 回測摘要（必填，字典格式，例如 {"win_rate": 0.6, "max_drawdown": 0.1, "total_return": 0.15}）
    
    回應資料：
    - **backtest_record_id**: 回測紀錄 ID（str）
    - **success**: 是否成功（bool）
    """
    logger.api_info("POST", "/backtests/histories")
    
    # 呼叫 Use Case
    result = use_case.execute(input_dto)
    
    # 使用 API 回應包裝器
    return api_response_with_logging(result.model_dump(), request)


@router.get(
    "/backtests/histories/detail",
    summary="取得回測歷史紀錄",
    description="根據回測紀錄 ID 取得回測歷史紀錄的詳細資訊",
    response_description="取得成功後返回回測歷史紀錄",
    responses=combine_responses(
        success_response(
            {
                "history": {
                    "backtest_record_id": 1,
                    "user_id": 1,
                    "strategy_id": 1,
                    "backtest_id": 1,
                    "summary": {
                        "win_rate": 0.6,
                        "max_drawdown": 0.1,
                        "total_return": 0.15
                    },
                    "executed_at": "2024-12-31T10:30:00"
                }
            },
            "取得成功"
        ),
        error_response(404, "BacktestNotFoundError", "Backtest history record not found", "回測歷史紀錄不存在"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
    )
)
@handle_api_errors
async def get_backtest_history_record(
    request: Request,
    backtest_record_id: int = Query(..., gt=0, description="回測紀錄 ID（整數）", example=1),
    use_case: GetBacktestHistoryRecordUseCase = Depends(get_get_backtest_history_record_use_case)
):
    """
    取得回測歷史紀錄
    
    根據回測紀錄 ID 取得回測歷史紀錄的詳細資訊，包括使用者 ID、策略 ID、回測任務 ID、回測摘要和執行時間。
    
    執行流程：
    1. 讀取 BacktestHistoryRepository
    2. 回傳 BacktestHistory
    
    查詢參數：
    - **backtest_record_id**: 回測紀錄 ID（必填，例如 1）
    
    回應資料：
    - **history**: 回測歷史紀錄實體
      - **backtest_record_id**: 回測紀錄 ID
      - **user_id**: 使用者 ID
      - **strategy_id**: 策略 ID
      - **backtest_id**: 回測任務 ID
      - **summary**: 回測摘要（字典格式）
      - **executed_at**: 執行時間（datetime）
    """
    logger.api_info("GET", "/backtests/histories/detail")
    
    # 建立 Input DTO
    input_dto = GetBacktestHistoryRecordInputDTO(backtest_record_id=backtest_record_id)
    
    # 呼叫 Use Case
    result = use_case.execute(input_dto)
    
    # 使用 API 回應包裝器
    return api_response_with_logging(result.model_dump(), request)


@router.get(
    "/backtests/capital-configs",
    summary="取得使用者所有回測資金設定",
    description="取得當前登入使用者的所有回測資金設定列表，用於 UI 選單顯示",
    response_description="返回回測資金設定列表",
    responses=combine_responses(
        success_response(
            {
                "configs": [
                    {
                        "id": 1,
                        "name": "保守 10 萬",
                        "initial_capital": 100000,
                        "created_at": "2025-01-01T10:00:00Z"
                    },
                    {
                        "id": 2,
                        "name": "激進 100 萬",
                        "initial_capital": 1000000,
                        "created_at": "2025-01-02T09:30:00Z"
                    }
                ]
            },
            "查詢成功"
        ),
        error_response(422, "BacktestValidationError", "Invalid user ID", "使用者 ID 驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
    )
)
@handle_api_errors
async def get_backtest_capital_configs(
    request: Request,
    use_case: GetBacktestCapitalConfigsUseCase = Depends(get_get_backtest_capital_configs_use_case)
):
    """
    取得使用者所有回測資金設定
    
    取得當前登入使用者的所有回測資金設定列表，只返回未刪除的設定。
    用於 UI 選單顯示，讓使用者選擇要使用的回測資金設定。
    
    **認證要求**: 需要在 Authorization header 中提供有效的 JWT token
    
    **回應資料**:
    - **configs**: 回測資金設定列表
      - **id**: 設定 ID
      - **name**: 使用者自訂名稱（例如：保守 10 萬、激進 100 萬）
      - **initial_capital**: 初始資金
      - **created_at**: 建立時間
    """
    logger.api_info("GET", "/backtests/capital-configs")
    
    # 從 middleware 中取得使用者資訊
    user_info = getattr(request.state, 'user', None)
    if not user_info:
        from src.shared.errors.system_error.auth_error import MissingTokenError
        raise MissingTokenError("Missing Authorization header")
    
    user_id = user_info.get('user_id')
    if not user_id:
        from src.shared.errors.system_error.auth_error import MissingTokenError
        raise MissingTokenError("Invalid user information")
    
    # 轉換 user_id 為整數
    try:
        user_id_int = int(user_id)
    except (ValueError, TypeError):
        from src.shared.errors.system_error.auth_error import MissingTokenError
        raise MissingTokenError("Invalid user ID format")
    
    # 呼叫 Use Case
    result = use_case.execute(user_id_int)
    
    # 使用 API 回應包裝器（使用 mode='json' 確保 Decimal 正確序列化）
    return api_response_with_logging(result.model_dump(mode='json'), request)


@router.get(
    "/backtests/capital-config/{config_id}",
    summary="依 ID 取得單一回測初始資金",
    description="回測引擎啟動時使用，取得指定回測資金設定的初始資金數字",
    response_description="返回回測資金設定資訊",
    responses=combine_responses(
        success_response(
            {
                "id": 2,
                "name": "激進 100 萬",
                "initial_capital": 1000000
            },
            "查詢成功"
        ),
        error_response(404, "BacktestValidationError", "Config not found or does not belong to user", "回測資金設定不存在或不屬於當前使用者"),
        error_response(422, "BacktestValidationError", "Invalid config ID or user ID", "設定 ID 或使用者 ID 驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
    )
)
@handle_api_errors
async def get_backtest_capital_config(
    request: Request,
    config_id: int,
    use_case: GetBacktestCapitalConfigUseCase = Depends(get_get_backtest_capital_config_use_case)
):
    """
    依 ID 取得單一回測初始資金
    
    回測引擎啟動時使用，取得指定回測資金設定的初始資金數字。
    系統會驗證該設定屬於當前使用者且未被刪除。
    
    **認證要求**: 需要在 Authorization header 中提供有效的 JWT token
    
    **路徑參數**:
    - **config_id**: 設定 ID（必填，整數，例如 2）
    
    **回應資料**:
    - **id**: 設定 ID
    - **name**: 使用者自訂名稱（例如：激進 100 萬）
    - **initial_capital**: 初始資金
    """
    logger.api_info("GET", f"/backtests/capital-config/{config_id}")
    
    # 從 middleware 中取得使用者資訊
    user_info = getattr(request.state, 'user', None)
    if not user_info:
        from src.shared.errors.system_error.auth_error import MissingTokenError
        raise MissingTokenError("Missing Authorization header")
    
    user_id = user_info.get('user_id')
    if not user_id:
        from src.shared.errors.system_error.auth_error import MissingTokenError
        raise MissingTokenError("Invalid user information")
    
    # 轉換 user_id 為整數
    try:
        user_id_int = int(user_id)
    except (ValueError, TypeError):
        from src.shared.errors.system_error.auth_error import MissingTokenError
        raise MissingTokenError("Invalid user ID format")
    
    # 呼叫 Use Case
    result = use_case.execute(config_id, user_id_int)
    
    # 使用 API 回應包裝器（使用 mode='json' 確保 Decimal 正確序列化）
    return api_response_with_logging(result.model_dump(mode='json'), request)


@router.post(
    "/backtests/capital-configs",
    summary="創建回測資金設定",
    description="為當前使用者創建一個新的回測資金設定",
    response_description="創建成功後返回資金設定資訊",
    responses=combine_responses(
        success_response(
            {
                "id": 1,
                "name": "保守 10 萬",
                "initial_capital": 100000.00,
                "created_at": "2025-01-01T10:00:00Z"
            },
            "創建成功"
        ),
        error_response(422, "BacktestValidationError", "Invalid capital config data", "資金設定資料驗證失敗"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
    )
)
@handle_api_errors
async def create_backtest_capital_config(
    request: Request,
    input_dto: CreateBacktestCapitalConfigInputDTO,
    use_case: CreateBacktestCapitalConfigUseCase = Depends(get_create_backtest_capital_config_use_case)
):
    """
    創建回測資金設定
    
    為當前登入使用者創建一個新的回測資金設定。系統會驗證輸入資料的有效性，並在成功後返回創建的資金設定資訊。
    
    **認證要求**: 需要在 Authorization header 中提供有效的 JWT token
    
    **注意**: 
    - 不需要傳遞 `user_id`，系統會自動從 JWT token 中取得當前登入使用者的 ID
    - 資金設定會自動歸屬到當前登入使用者
    
    **請求參數**:
    - **name**: 使用者自訂名稱（必填，例如：保守 10 萬、激進 100 萬）
    - **initial_capital**: 初始資金（必填，必須大於 0，例如 100000.00）
    
    **回應資料**:
    - **id**: 資金設定 ID
    - **name**: 使用者自訂名稱
    - **initial_capital**: 初始資金
    - **created_at**: 建立時間
    """
    logger.api_info("POST", "/backtests/capital-configs")
    
    # 從 middleware 中取得使用者資訊
    user_info = getattr(request.state, 'user', None)
    if not user_info:
        from src.shared.errors.system_error.auth_error import MissingTokenError
        raise MissingTokenError("Missing Authorization header")
    
    user_id = user_info.get('user_id')
    if not user_id:
        from src.shared.errors.system_error.auth_error import MissingTokenError
        raise MissingTokenError("Invalid user information")
    
    # 轉換 user_id 為整數
    try:
        user_id_int = int(user_id)
    except (ValueError, TypeError):
        from src.shared.errors.system_error.auth_error import MissingTokenError
        raise MissingTokenError("Invalid user ID format")
    
    # 呼叫 Use Case
    result = use_case.execute(input_dto, user_id_int)
    
    # 使用 API 回應包裝器（使用 mode='json' 確保 Decimal 正確序列化）
    return api_response_with_logging(result.model_dump(mode='json'), request)


@router.put(
    "/backtests/capital-config/{config_id}",
    summary="更新回測資金設定",
    description="更新當前使用者的回測資金設定，可更新名稱或初始資金",
    response_description="更新成功後返回最新資金設定資訊",
    responses=combine_responses(
        success_response(
            {
                "id": 1,
                "name": "保守 20 萬",
                "initial_capital": 200000.00,
                "updated_at": "2025-01-02T10:00:00Z"
            },
            "更新成功"
        ),
        error_response(404, "BacktestNotFoundError", "Capital config not found", "資金設定不存在"),
        error_response(422, "BacktestValidationError", "Invalid capital config data or permission denied", "資金設定資料驗證失敗或權限不足"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
    )
)
@handle_api_errors
async def update_backtest_capital_config(
    request: Request,
    config_id: int,
    input_dto: UpdateBacktestCapitalConfigInputDTO,
    use_case: UpdateBacktestCapitalConfigUseCase = Depends(get_update_backtest_capital_config_use_case)
):
    """
    更新回測資金設定
    
    更新當前登入使用者的回測資金設定。可以更新名稱或初始資金，至少要提供一個欄位。
    系統會驗證該設定屬於當前使用者且未被刪除。
    
    **認證要求**: 需要在 Authorization header 中提供有效的 JWT token
    
    **路徑參數**:
    - **config_id**: 資金設定 ID（必填，整數，例如 1）
    
    **請求參數**:
    - **name**: 使用者自訂名稱（選填，例如：保守 20 萬）
    - **initial_capital**: 初始資金（選填，必須大於 0，例如 200000.00）
    
    **回應資料**:
    - **id**: 資金設定 ID
    - **name**: 使用者自訂名稱
    - **initial_capital**: 初始資金
    - **updated_at**: 更新時間
    """
    logger.api_info("PUT", f"/backtests/capital-config/{config_id}")
    
    # 從 middleware 中取得使用者資訊
    user_info = getattr(request.state, 'user', None)
    if not user_info:
        from src.shared.errors.system_error.auth_error import MissingTokenError
        raise MissingTokenError("Missing Authorization header")
    
    user_id = user_info.get('user_id')
    if not user_id:
        from src.shared.errors.system_error.auth_error import MissingTokenError
        raise MissingTokenError("Invalid user information")
    
    # 轉換 user_id 為整數
    try:
        user_id_int = int(user_id)
    except (ValueError, TypeError):
        from src.shared.errors.system_error.auth_error import MissingTokenError
        raise MissingTokenError("Invalid user ID format")
    
    # 呼叫 Use Case
    result = use_case.execute(config_id, input_dto, user_id_int)
    
    # 使用 API 回應包裝器（使用 mode='json' 確保 Decimal 正確序列化）
    return api_response_with_logging(result.model_dump(mode='json'), request)


@router.delete(
    "/backtests/capital-config/{config_id}",
    summary="刪除回測資金設定（軟刪除）",
    description="軟刪除當前使用者的回測資金設定，將 deleted_at 設為當前時間",
    response_description="刪除成功後返回刪除資訊",
    responses=combine_responses(
        success_response(
            {
                "id": 1,
                "success": True,
                "deleted_at": "2025-01-03T10:00:00Z"
            },
            "刪除成功"
        ),
        error_response(404, "BacktestNotFoundError", "Capital config not found", "資金設定不存在"),
        error_response(422, "BacktestValidationError", "Permission denied", "權限不足"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
    )
)
@handle_api_errors
async def delete_backtest_capital_config(
    request: Request,
    config_id: int,
    use_case: DeleteBacktestCapitalConfigUseCase = Depends(get_delete_backtest_capital_config_use_case)
):
    """
    刪除回測資金設定（軟刪除）
    
    軟刪除當前登入使用者的回測資金設定，將 deleted_at 設為當前時間。
    系統會驗證該設定屬於當前使用者且未被刪除。
    
    **認證要求**: 需要在 Authorization header 中提供有效的 JWT token
    
    **路徑參數**:
    - **config_id**: 資金設定 ID（必填，整數，例如 1）
    
    **回應資料**:
    - **id**: 資金設定 ID
    - **success**: 刪除是否成功（True）
    - **deleted_at**: 刪除時間（軟刪除）
    """
    logger.api_info("DELETE", f"/backtests/capital-config/{config_id}")
    
    # 從 middleware 中取得使用者資訊
    user_info = getattr(request.state, 'user', None)
    if not user_info:
        from src.shared.errors.system_error.auth_error import MissingTokenError
        raise MissingTokenError("Missing Authorization header")
    
    user_id = user_info.get('user_id')
    if not user_id:
        from src.shared.errors.system_error.auth_error import MissingTokenError
        raise MissingTokenError("Invalid user information")
    
    # 轉換 user_id 為整數
    try:
        user_id_int = int(user_id)
    except (ValueError, TypeError):
        from src.shared.errors.system_error.auth_error import MissingTokenError
        raise MissingTokenError("Invalid user ID format")
    
    # 呼叫 Use Case
    result = use_case.execute(config_id, user_id_int)
    
    # 使用 API 回應包裝器
    return api_response_with_logging(result.model_dump(), request)


@router.post(
    "/stock-pool-backtest",
    summary="執行股票池回測",
    description="對指定股票池中的每個股票進行獨立回測，使用指定策略和資金配置",
    response_description="回測完成後返回每個股票的回測結果統計",
    responses=combine_responses(
        success_response(
            {
                "success": True,
                "initial_capital": 100000.0,
                "results": [
                    {
                        "symbol": "AAPL",
                        "annualized_return": 0.15,
                        "total_return": 0.15,
                        "max_profit": 5000.0,
                        "max_loss": -2000.0,
                        "win_rate": 0.6,
                        "trade_records": []
                    }
                ]
            },
            "回測成功"
        ),
        error_response(404, "BacktestNotFoundError", "Capital config or stock pool not found", "資金設定或股票池不存在"),
        error_response(422, "BacktestValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
    )
)
@handle_api_errors
async def execute_stock_pool_backtest(
    request: Request,
    input_dto: ExecuteStockPoolBacktestInputDTO,
    use_case: ExecuteStockPoolBacktestUseCase = Depends(get_execute_stock_pool_backtest_use_case)
):
    """
    執行股票池回測
    
    對指定股票池中的每個股票進行獨立回測。每個股票使用相同的初始資金和策略，但回測結果分別計算。
    
    **流程**：
    1. 從資金池配置取得初始資金
    2. 從股票池取得股票列表
    3. 取得策略需要的指標列表
    4. 對每個股票進行獨立回測：
       - 從開始日期到結束日期，每天評估策略
       - 執行買賣交易，管理 trade.cash 和 trade.position_size
       - 記錄每次交易
    5. 計算每個股票的統計結果（年化報酬率、最大虧損、最大收益、勝率、總收益）
    
    **認證要求**: 不需要認證（但如果是 user 類型的股票池，則需要驗證權限）
    
    **請求參數**:
    - **capital_config_id**: 資金池配置 ID（必填，整數，例如 1）
    - **stock_pool_id**: 股票池 ID（必填，整數，例如 1）
    - **stock_pool_type**: 股票池類型（必填，'default' 或 'user'）
    - **strategy_id**: 策略 ID（必填，整數，例如 1）
    - **start_date**: 開始日期（必填，格式：YYYY-MM-DD，例如 "2024-01-01"）
    - **end_date**: 結束日期（必填，格式：YYYY-MM-DD，例如 "2024-12-31"）
    - **use_integer_shares**: 是否使用整數股數（可選，布林值，預設為 true）。true: 按能買的整數股數購買（向下取整）；false: 實際 all in（可能有小數股數）
    
    **回應資料**:
    - **success**: 是否成功（True）
    - **initial_capital**: 初始資金
    - **results**: 每個股票的回測結果列表，每個結果包含：
      - **symbol**: 股票代碼
      - **annualized_return**: 年化報酬率
      - **total_return**: 總收益（百分比）
      - **max_profit**: 最大收益
      - **max_loss**: 最大虧損
      - **win_rate**: 勝率（0-1之間）
      - **trade_records**: 交易記錄列表
    """
    logger.api_info("POST", "/stock-pool-backtest")
    
    # 如果是 user 類型的股票池，需要從 JWT token 中提取 user_id 進行驗證
    user_id = None
    if input_dto.stock_pool_type == "user":
        user_info = getattr(request.state, 'user', None)
        if not user_info:
            from src.shared.errors.system_error.auth_error import MissingTokenError
            raise MissingTokenError("Missing Authorization header (required for user stock pool)")
        user_id = user_info.get('user_id')
        if user_id:
            try:
                user_id = int(user_id)
            except (ValueError, TypeError):
                from src.shared.errors.system_error.auth_error import MissingTokenError
                raise MissingTokenError("Invalid user ID format")
    
    # 執行回測（使用 asyncio.to_thread 將同步操作轉換為異步）
    # user_id 參數是可選的，如果為 None 則不進行用戶驗證（適用於 default 類型的股票池）
    logger.info(f"execute_stock_pool_backtest - 開始執行回測，strategy_id={input_dto.strategy_id}, stock_pool_id={input_dto.stock_pool_id}")
    result = await asyncio.to_thread(use_case.execute, input_dto, user_id)
    
    # 記錄結果統計
    result_count = len(result.results) if result.results else 0
    logger.info(f"execute_stock_pool_backtest - 回測完成，共 {result_count} 個股票結果")
    
    # 序列化結果並記錄大小
    result_dict = result.model_dump(mode='json')
    try:
        import json
        result_size = len(json.dumps(result_dict, default=str))
        logger.info(f"execute_stock_pool_backtest - 響應數據大小: {result_size / 1024 / 1024:.2f} MB")
    except Exception as e:
        logger.warn(f"execute_stock_pool_backtest - 計算響應大小失敗: {e}")
    
    # 使用 API 回應包裝器（處理 Decimal 序列化）
    return api_response_with_logging(result_dict, request)


@router.post(
    "/filter-stocks-by-backtest",
    summary="基於回測結果篩選股票",
    description="對指定股票列表執行回測，根據篩選條件（年化報酬率、總收益、勝率）篩選符合條件的股票",
    response_description="返回符合條件的股票代碼列表",
    responses=combine_responses(
        success_response(
            {
                "success": True,
                "filtered_symbols": ["AAPL", "MSFT", "GOOGL"]
            },
            "篩選成功"
        ),
        error_response(404, "BacktestNotFoundError", "Capital config or stock pool not found", "資金設定或股票池不存在"),
        error_response(422, "BacktestValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
    )
)
@handle_api_errors
async def filter_stocks_by_backtest(
    request: Request,
    input_dto: FilterStocksByBacktestInputDTO,
    use_case: FilterStocksByBacktestUseCase = Depends(get_filter_stocks_by_backtest_use_case)
):
    """
    基於回測結果篩選股票

    對指定股票列表執行回測，根據篩選條件（年化報酬率、總收益、勝率）篩選符合條件的股票。

    **流程**：
    1. 根據 use_exchanges 參數決定使用交易所或股票池取得股票列表
       - 如果 use_exchanges=True：使用 exchanges 參數取得符合交易所條件的股票列表（只包含 is_active=True 的股票）
       - 如果 use_exchanges=False：使用 stock_pool_id 和 stock_pool_type 參數取得股票池中的股票列表
    2. 一次性批量獲取所有股票的 K 線數據（性能優化）
    3. 對每個股票執行回測
    4. 根據篩選條件篩選符合條件的股票
    5. 返回符合條件的股票代碼列表

    **認證要求**: 
    - 當 use_exchanges=False 且 stock_pool_type="user" 時需要認證

    **請求參數**:
    - **capital_config_id**: 資金池配置 ID（必填，整數，例如 1）
    - **use_exchanges**: 是否使用交易所選項（必填，布林值）
      - True: 使用 exchanges 參數，不傳 stock_pool_id 和 stock_pool_type 也可以
      - False: 使用 stock_pool_id 和 stock_pool_type 參數，不傳 exchanges 也可以
    - **exchanges**: 交易所列表（當 use_exchanges=True 時使用，可選，預設為 ['NASDAQ', 'NYSE']）
    - **stock_pool_id**: 股票池 ID（當 use_exchanges=False 時必填，整數，例如 1）
    - **stock_pool_type**: 股票池類型（當 use_exchanges=False 時必填，'default' 或 'user'）
    - **strategy_id**: 策略 ID（必填，整數，例如 1）
    - **start_date**: 開始日期（必填，格式：YYYY-MM-DD，例如 "2024-01-01"）
    - **end_date**: 結束日期（必填，格式：YYYY-MM-DD，例如 "2024-12-31"）
    - **use_integer_shares**: 是否使用整數股數（可選，布林值，預設為 True）
    - **min_annualized_return**: 最小年化報酬率（可選，浮點數，百分比，例如 15.0 表示 15%）
    - **min_total_return**: 最小總收益（可選，浮點數，百分比，例如 10.0 表示 10%）
    - **min_win_rate**: 最小勝率（可選，浮點數，百分比，例如 60.0 表示 60%）

    **回應資料**:
    - **success**: 是否成功（True）
    - **filtered_symbols**: 符合條件的股票代碼列表
    """
    logger.api_info("POST", "/filter-stocks-by-backtest")
    
    # 從 JWT token 中提取 user_id（如果需要）
    user_id = None
    if hasattr(request.state, 'user') and request.state.user:
        user_id_raw = request.state.user.get('user_id')
        if user_id_raw:
            try:
                user_id = int(user_id_raw)  # 轉換為整數類型
            except (ValueError, TypeError):
                from src.shared.errors.system_error.auth_error import MissingTokenError
                raise MissingTokenError("Invalid user ID format")
    
    # 執行篩選（使用 asyncio.to_thread 將同步操作轉換為異步）
    result = await asyncio.to_thread(use_case.execute, input_dto, user_id)
    
    # 使用 API 回應包裝器
    return api_response_with_logging(result.model_dump(mode='json'), request)

