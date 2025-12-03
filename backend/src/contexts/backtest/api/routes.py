"""
routes.py - Backtest API Routes
提供 Backtest Context 的 API 端點
"""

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

# Infra 層 Repository 實作
from src.contexts.backtest.infra.repositories.sql_backtest_repository import SqlBacktestRepository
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


# 創建路由器
router = APIRouter(
    prefix="",
    tags=["回測管理"],
    responses=error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
)


# ==================== 依賴注入函數 ====================

def get_backtest_repository() -> SqlBacktestRepository:
    """取得 Backtest Repository 依賴"""
    return SqlBacktestRepository()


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
    """取得 UserCapitalPool Repository 依賴"""
    return SqlUserCapitalPoolAdapter()


def get_strategy_position_repository() -> SqlStrategyPositionAdapter:
    """取得 StrategyPosition Repository 依賴"""
    return SqlStrategyPositionAdapter()


def get_market_data_service() -> MarketDataService:
    """取得 MarketData Service 依賴"""
    return MarketDataAdapter()


def get_strategy_language_service() -> StrategyLanguageService:
    """取得 StrategyLanguage Service 依賴"""
    return StrategyLanguageAdapter()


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
    strategy_language_service: StrategyLanguageService = Depends(get_strategy_language_service),
    simulate_buy_action_use_case: SimulateBuyActionUseCase = Depends(get_simulate_buy_action_use_case),
    simulate_sell_action_use_case: SimulateSellActionUseCase = Depends(get_simulate_sell_action_use_case),
    calculate_daily_position_state_use_case: CalculateDailyPositionStateUseCase = Depends(get_calculate_daily_position_state_use_case),
    generate_equity_curve_use_case: GenerateEquityCurveUseCase = Depends(get_generate_equity_curve_use_case),
    calculate_drawdown_and_win_rate_use_case: CalculateDrawdownAndWinRateUseCase = Depends(get_calculate_drawdown_and_win_rate_use_case),
    save_backtest_result_use_case: SaveBacktestResultUseCase = Depends(get_save_backtest_result_use_case)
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
        save_backtest_result_use_case=save_backtest_result_use_case
    )


# ==================== API 端點 ====================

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
    - **backtest_id**: 回測任務 ID（必填，例如 "backtest-001"）
    
    回應資料：
    - **success**: 是否成功（bool）
    """
    logger.api_info("POST", "/backtests/execution-jobs")
    
    # 呼叫 Use Case
    result = use_case.execute(input_dto)
    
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
    - **backtest_id**: 回測任務 ID（必填，例如 "backtest-001"）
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
    - **backtest_id**: 回測任務 ID（必填，例如 "backtest-001"）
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
    backtest_id: str = Query(..., description="回測任務 ID", example="backtest-001"),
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
    - **backtest_id**: 回測任務 ID（必填，例如 "backtest-001"）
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
    backtest_id: str = Query(..., description="回測任務 ID", example="backtest-001"),
    use_case: GenerateTradeRecordsUseCase = Depends(get_generate_trade_records_use_case)
):
    """
    生成交易紀錄
    
    取得指定回測任務的所有交易紀錄，依日期排序。
    
    執行流程：
    1. 取得全部 TradeRecord
    2. 依日期排序
    
    查詢參數：
    - **backtest_id**: 回測任務 ID（必填，例如 "backtest-001"）
    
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
    backtest_id: str = Query(..., description="回測任務 ID", example="backtest-001"),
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
    - **backtest_id**: 回測任務 ID（必填，例如 "backtest-001"）
    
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
    - **backtest_id**: 回測任務 ID（必填，例如 "backtest-001"）
    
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
    - **backtest_id**: 回測任務 ID（必填，例如 "backtest-001"）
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
                "backtest_record_id": "backtest-record-001",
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
    - **backtest_id**: 回測任務 ID（必填，例如 "backtest-001"）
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
                    "backtest_record_id": "backtest-record-001",
                    "user_id": "user-001",
                    "strategy_id": "strategy-001",
                    "backtest_id": "backtest-001",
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
    backtest_record_id: str = Query(..., description="回測紀錄 ID", example="backtest-record-001"),
    use_case: GetBacktestHistoryRecordUseCase = Depends(get_get_backtest_history_record_use_case)
):
    """
    取得回測歷史紀錄
    
    根據回測紀錄 ID 取得回測歷史紀錄的詳細資訊，包括使用者 ID、策略 ID、回測任務 ID、回測摘要和執行時間。
    
    執行流程：
    1. 讀取 BacktestHistoryRepository
    2. 回傳 BacktestHistory
    
    查詢參數：
    - **backtest_record_id**: 回測紀錄 ID（必填，例如 "backtest-record-001"）
    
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

