"""
routes.py - Alert API Routes
提供 Alert Context 的 API 端點
"""

from fastapi import APIRouter, Request, Depends, Query
from typing import Optional

from src.contexts.alert.app import (
    CreateMonitorConfigUseCase,
    GetMonitorConfigUseCase,
    UpdateMonitorConfigUseCase,
    ExecuteStrategyMonitoringCycleUseCase,
    EvaluateBuySignalUseCase,
    EvaluateSellSignalUseCase,
    WriteAlertLogUseCase,
    PushAlertNotificationUseCase,
    BatchPushAlertNotificationUseCase,
    CreateMonitorConfigInputDTO,
    CreateMonitorConfigOutputDTO,
    GetMonitorConfigInputDTO,
    GetMonitorConfigOutputDTO,
    UpdateMonitorConfigInputDTO,
    UpdateMonitorConfigOutputDTO,
    ExecuteStrategyMonitoringCycleInputDTO,
    ExecuteStrategyMonitoringCycleOutputDTO,
    EvaluateBuySignalInputDTO,
    EvaluateBuySignalOutputDTO,
    EvaluateSellSignalInputDTO,
    EvaluateSellSignalOutputDTO,
    WriteAlertLogInputDTO,
    WriteAlertLogOutputDTO,
    PushAlertNotificationInputDTO,
    PushAlertNotificationOutputDTO,
    BatchPushAlertNotificationInputDTO,
    BatchPushAlertNotificationOutputDTO,
)
from src.contexts.alert.infra.repositories.sql_monitor_config_repository import SqlMonitorConfigRepository
from src.contexts.alert.infra.repositories.sql_strategy_monitor_task_repository import SqlStrategyMonitorTaskRepository
from src.contexts.alert.infra.repositories.sql_alert_log_repository import SqlAlertLogRepository
from src.contexts.alert.app.services.use_cases.create_monitor_config_use_case import StockPoolService
from src.contexts.alert.app.services.use_cases.evaluate_buy_signal_use_case import StrategyEvaluationService
from src.contexts.alert.app.services.use_cases.push_alert_notification_use_case import NotificationService
from src.contexts.alert.app.services.use_cases.execute_strategy_monitoring_cycle_use_case import MarketDataService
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
    tags=["警報管理"],
    responses=error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
)


# 依賴注入函數
def get_monitor_config_repository() -> SqlMonitorConfigRepository:
    """取得 MonitorConfig Repository 依賴"""
    return SqlMonitorConfigRepository()


def get_strategy_monitor_task_repository() -> SqlStrategyMonitorTaskRepository:
    """取得 StrategyMonitorTask Repository 依賴"""
    return SqlStrategyMonitorTaskRepository()


def get_alert_log_repository() -> SqlAlertLogRepository:
    """取得 AlertLog Repository 依賴"""
    return SqlAlertLogRepository()


def get_stock_pool_service() -> Optional[StockPoolService]:
    """
    取得 StockPool Service 依賴
    
    注意：實際實作時需要在 Infrastructure 層提供適配器
    目前返回 None，表示不使用股票池服務
    """
    return None


def get_strategy_evaluation_service() -> Optional[StrategyEvaluationService]:
    """
    取得 StrategyEvaluation Service 依賴
    
    注意：實際實作時需要在 Infrastructure 層提供適配器
    目前返回 None，表示不使用策略評估服務
    """
    return None


def get_notification_service() -> Optional[NotificationService]:
    """
    取得 Notification Service 依賴
    
    注意：實際實作時需要在 Infrastructure 層提供適配器
    目前返回 None，表示不使用通知服務
    """
    return None


def get_market_data_service() -> Optional[MarketDataService]:
    """
    取得 MarketData Service 依賴
    
    注意：實際實作時需要在 Infrastructure 層提供適配器
    目前返回 None，表示不使用市場資料服務
    """
    return None


def get_create_monitor_config_use_case(
    monitor_config_repository: SqlMonitorConfigRepository = Depends(get_monitor_config_repository),
    strategy_monitor_task_repository: SqlStrategyMonitorTaskRepository = Depends(get_strategy_monitor_task_repository),
    stock_pool_service: Optional[StockPoolService] = Depends(get_stock_pool_service)
) -> CreateMonitorConfigUseCase:
    """取得 CreateMonitorConfigUseCase 依賴"""
    return CreateMonitorConfigUseCase(
        monitor_config_repository=monitor_config_repository,
        strategy_monitor_task_repository=strategy_monitor_task_repository,
        stock_pool_service=stock_pool_service
    )


def get_get_monitor_config_use_case(
    monitor_config_repository: SqlMonitorConfigRepository = Depends(get_monitor_config_repository)
) -> GetMonitorConfigUseCase:
    """取得 GetMonitorConfigUseCase 依賴"""
    return GetMonitorConfigUseCase(
        monitor_config_repository=monitor_config_repository
    )


def get_update_monitor_config_use_case(
    monitor_config_repository: SqlMonitorConfigRepository = Depends(get_monitor_config_repository),
    strategy_monitor_task_repository: SqlStrategyMonitorTaskRepository = Depends(get_strategy_monitor_task_repository),
    stock_pool_service: Optional[StockPoolService] = Depends(get_stock_pool_service)
) -> UpdateMonitorConfigUseCase:
    """取得 UpdateMonitorConfigUseCase 依賴"""
    return UpdateMonitorConfigUseCase(
        monitor_config_repository=monitor_config_repository,
        strategy_monitor_task_repository=strategy_monitor_task_repository,
        stock_pool_service=stock_pool_service
    )


def get_write_alert_log_use_case(
    alert_log_repository: SqlAlertLogRepository = Depends(get_alert_log_repository)
) -> WriteAlertLogUseCase:
    """取得 WriteAlertLogUseCase 依賴"""
    return WriteAlertLogUseCase(
        alert_log_repository=alert_log_repository
    )


def get_push_alert_notification_use_case(
    notification_service: Optional[NotificationService] = Depends(get_notification_service)
) -> PushAlertNotificationUseCase:
    """
    取得 PushAlertNotificationUseCase 依賴
    
    注意：NotificationService 必須提供，請在 Infrastructure 層實作適配器
    如果為 None，會在 Use Case 執行時拋出錯誤
    """
    if notification_service is None:
        # 建立一個會拋出 NotImplementedError 的服務實例
        # 這樣可以在 Use Case 執行時提供更清楚的錯誤訊息
        class DummyNotificationService(NotificationService):
            def push_notification(self, message):
                raise NotImplementedError(
                    "NotificationService 必須提供，請在 Infrastructure 層實作適配器"
                )
        notification_service = DummyNotificationService()
    return PushAlertNotificationUseCase(
        notification_service=notification_service
    )


def get_batch_push_alert_notification_use_case(
    notification_service: Optional[NotificationService] = Depends(get_notification_service)
) -> BatchPushAlertNotificationUseCase:
    """
    取得 BatchPushAlertNotificationUseCase 依賴
    
    注意：NotificationService 必須提供，請在 Infrastructure 層實作適配器
    如果為 None，會在 Use Case 執行時拋出錯誤
    """
    if notification_service is None:
        # 建立一個會拋出 NotImplementedError 的服務實例
        class DummyNotificationService(NotificationService):
            def push_notification(self, message):
                raise NotImplementedError(
                    "NotificationService 必須提供，請在 Infrastructure 層實作適配器"
                )
        notification_service = DummyNotificationService()
    return BatchPushAlertNotificationUseCase(
        notification_service=notification_service
    )


def get_evaluate_buy_signal_use_case(
    strategy_evaluation_service: Optional[StrategyEvaluationService] = Depends(get_strategy_evaluation_service)
) -> EvaluateBuySignalUseCase:
    """
    取得 EvaluateBuySignalUseCase 依賴
    
    注意：StrategyEvaluationService 必須提供，請在 Infrastructure 層實作適配器
    如果為 None，會在 Use Case 執行時拋出錯誤
    """
    if strategy_evaluation_service is None:
        # 建立一個會拋出 NotImplementedError 的服務實例
        class DummyStrategyEvaluationService(StrategyEvaluationService):
            def evaluate_buy_signal(self, strategy_id: str, symbol: str):
                raise NotImplementedError(
                    "StrategyEvaluationService 必須提供，請在 Infrastructure 層實作適配器"
                )
            def evaluate_sell_signal(self, strategy_id: str, symbol: str):
                raise NotImplementedError(
                    "StrategyEvaluationService 必須提供，請在 Infrastructure 層實作適配器"
                )
        strategy_evaluation_service = DummyStrategyEvaluationService()
    return EvaluateBuySignalUseCase(
        strategy_evaluation_service=strategy_evaluation_service
    )


def get_evaluate_sell_signal_use_case(
    strategy_evaluation_service: Optional[StrategyEvaluationService] = Depends(get_strategy_evaluation_service)
) -> EvaluateSellSignalUseCase:
    """
    取得 EvaluateSellSignalUseCase 依賴
    
    注意：StrategyEvaluationService 必須提供，請在 Infrastructure 層實作適配器
    如果為 None，會在 Use Case 執行時拋出錯誤
    """
    if strategy_evaluation_service is None:
        # 建立一個會拋出 NotImplementedError 的服務實例
        class DummyStrategyEvaluationService(StrategyEvaluationService):
            def evaluate_buy_signal(self, strategy_id: str, symbol: str):
                raise NotImplementedError(
                    "StrategyEvaluationService 必須提供，請在 Infrastructure 層實作適配器"
                )
            def evaluate_sell_signal(self, strategy_id: str, symbol: str):
                raise NotImplementedError(
                    "StrategyEvaluationService 必須提供，請在 Infrastructure 層實作適配器"
                )
        strategy_evaluation_service = DummyStrategyEvaluationService()
    return EvaluateSellSignalUseCase(
        strategy_evaluation_service=strategy_evaluation_service
    )


def get_execute_strategy_monitoring_cycle_use_case(
    strategy_monitor_task_repository: SqlStrategyMonitorTaskRepository = Depends(get_strategy_monitor_task_repository),
    monitor_config_repository: SqlMonitorConfigRepository = Depends(get_monitor_config_repository),
    strategy_evaluation_service: Optional[StrategyEvaluationService] = Depends(get_strategy_evaluation_service),
    write_alert_log_use_case: WriteAlertLogUseCase = Depends(get_write_alert_log_use_case),
    batch_push_alert_notification_use_case: BatchPushAlertNotificationUseCase = Depends(get_batch_push_alert_notification_use_case),
    market_data_service: Optional[MarketDataService] = Depends(get_market_data_service)
) -> ExecuteStrategyMonitoringCycleUseCase:
    """
    取得 ExecuteStrategyMonitoringCycleUseCase 依賴
    
    注意：StrategyEvaluationService 和 MarketDataService 必須提供，請在 Infrastructure 層實作適配器
    如果為 None，會在 Use Case 執行時拋出錯誤
    """
    if strategy_evaluation_service is None:
        # 建立一個會拋出 NotImplementedError 的服務實例
        class DummyStrategyEvaluationService(StrategyEvaluationService):
            def evaluate_buy_signal(self, strategy_id: str, symbol: str):
                raise NotImplementedError(
                    "StrategyEvaluationService 必須提供，請在 Infrastructure 層實作適配器"
                )
            def evaluate_sell_signal(self, strategy_id: str, symbol: str):
                raise NotImplementedError(
                    "StrategyEvaluationService 必須提供，請在 Infrastructure 層實作適配器"
                )
        strategy_evaluation_service = DummyStrategyEvaluationService()
    
    if market_data_service is None:
        # 建立一個會拋出 NotImplementedError 的服務實例
        class DummyMarketDataService(MarketDataService):
            def get_current_price(self, symbol: str) -> float:
                raise NotImplementedError(
                    "MarketDataService 必須提供，請在 Infrastructure 層實作適配器"
                )
        market_data_service = DummyMarketDataService()
    
    return ExecuteStrategyMonitoringCycleUseCase(
        strategy_monitor_task_repository=strategy_monitor_task_repository,
        monitor_config_repository=monitor_config_repository,
        strategy_evaluation_service=strategy_evaluation_service,
        write_alert_log_use_case=write_alert_log_use_case,
        batch_push_alert_notification_use_case=batch_push_alert_notification_use_case,
        market_data_service=market_data_service
    )


@router.post(
    "/monitor-configs",
    summary="建立監督設定",
    description="為指定使用者和策略建立新的監督設定，支援使用 symbols 或股票池作為監督來源",
    response_description="建立成功後返回監督設定 ID",
    responses=combine_responses(
        success_response(
            {
                "monitor_config_id": "monitor-config-abc-123",
                "success": True
            },
            "建立成功"
        ),
        error_response(422, "AlertValidationError", "Either symbols or stock_pool_id must be provided", "symbols 與 stock_pool_id 至少其一必須提供"),
        error_response(422, "AlertValidationError", "Invalid execution frequency", "執行頻率格式不正確"),
        error_response(422, "AlertValidationError", "Invalid monitor config data", "監督設定資料不合法"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
    )
)
@handle_api_errors
async def create_monitor_config(
    request: Request,
    input_dto: CreateMonitorConfigInputDTO,
    use_case: CreateMonitorConfigUseCase = Depends(get_create_monitor_config_use_case)
):
    """
    建立監督設定
    
    為指定使用者和策略建立新的監督設定。監督設定用於定期執行策略評估並產生警報。
    
    建立時需要提供：
    - **user_id**: 使用者 ID（必填，例如 "user-001"）
    - **strategy_id**: 策略 ID（必填，例如 "strategy-001"）
    - **symbols**: 股票代碼列表（可選，例如 ["AAPL", "MSFT"]）
    - **stock_pool_id**: 股票池 ID（可選，例如 "pool-001"）
    - **execution_frequency**: 執行頻率（必填，Cron 表達式，例如 "0 * * * *"）
    
    注意：symbols 與 stock_pool_id 至少其一必須提供。如果提供 stock_pool_id，系統會自動 snapshot 股票池的 symbols。
    
    - **user_id**: 使用者 ID（必填）
    - **strategy_id**: 策略 ID（必填）
    - **symbols**: 股票代碼列表（可選）
    - **stock_pool_id**: 股票池 ID（可選）
    - **execution_frequency**: 執行頻率（必填，Cron 表達式）
    """
    logger.api_info("POST", "/monitor-configs")
    
    # 呼叫 Use Case
    result = use_case.execute(input_dto)
    
    # 使用 API 回應包裝器
    return api_response_with_logging(result.model_dump(), request)


@router.get(
    "/monitor-configs/detail",
    summary="取得監督設定",
    description="根據監督設定 ID 取得監督設定的詳細資訊",
    response_description="取得成功後返回監督設定資料",
    responses=combine_responses(
        success_response(
            {
                "config": {
                    "monitor_config_id": "monitor-config-abc-123",
                    "user_id": "user-001",
                    "strategy_id": "strategy-001",
                    "symbols": ["AAPL", "MSFT"],
                    "stock_pool_id": None,
                    "snapshot_stock_pool_symbols": [],
                    "execution_frequency": "0 * * * *"
                }
            },
            "取得成功"
        ),
        error_response(404, "AlertNotFoundError", "Monitor config not found", "監督設定不存在"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
    )
)
@handle_api_errors
async def get_monitor_config(
    request: Request,
    monitor_config_id: str = Query(..., description="監督設定 ID", example="monitor-config-abc-123"),
    use_case: GetMonitorConfigUseCase = Depends(get_get_monitor_config_use_case)
):
    """
    取得監督設定
    
    根據監督設定 ID 取得監督設定的詳細資訊，包括使用者 ID、策略 ID、監督的股票列表、執行頻率等。
    
    查詢參數：
    - **monitor_config_id**: 監督設定 ID（必填，例如 "monitor-config-abc-123"）
    
    監督設定資訊包括：
    - **monitor_config_id**: 監督設定 ID
    - **user_id**: 使用者 ID
    - **strategy_id**: 策略 ID
    - **symbols**: 股票代碼列表（如果使用 symbols 作為來源）
    - **stock_pool_id**: 股票池 ID（如果使用股票池作為來源）
    - **snapshot_stock_pool_symbols**: 股票池快照的 symbols（如果使用股票池）
    - **execution_frequency**: 執行頻率（Cron 表達式）
    
    - **monitor_config_id**: 監督設定 ID（必填，查詢參數）
    """
    logger.api_info("GET", "/monitor-configs/detail")
    
    # 建立輸入 DTO
    input_dto = GetMonitorConfigInputDTO(
        monitor_config_id=monitor_config_id
    )
    
    # 呼叫 Use Case
    result = use_case.execute(input_dto)
    
    # 使用 API 回應包裝器
    return api_response_with_logging(result.model_dump(), request)


@router.put(
    "/monitor-configs",
    summary="更新監督設定",
    description="更新現有監督設定的 symbols、stock_pool_id 或執行頻率",
    response_description="更新成功後返回成功狀態",
    responses=combine_responses(
        success_response(
            {
                "success": True
            },
            "更新成功"
        ),
        error_response(404, "AlertNotFoundError", "Monitor config not found", "監督設定不存在"),
        error_response(422, "AlertValidationError", "Invalid execution frequency", "執行頻率格式不正確"),
        error_response(422, "AlertValidationError", "Invalid monitor config data", "監督設定資料不合法"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
    )
)
@handle_api_errors
async def update_monitor_config(
    request: Request,
    input_dto: UpdateMonitorConfigInputDTO,
    use_case: UpdateMonitorConfigUseCase = Depends(get_update_monitor_config_use_case)
):
    """
    更新監督設定
    
    更新現有監督設定的 symbols、stock_pool_id 或執行頻率。可以單獨更新其中一項或多項。
    
    更新時需要提供：
    - **monitor_config_id**: 監督設定 ID（必填，例如 "monitor-config-abc-123"）
    - **symbols**: 股票代碼列表（可選，例如 ["GOOGL", "AMZN"]）
    - **stock_pool_id**: 股票池 ID（可選，例如 "pool-002"）
    - **execution_frequency**: 執行頻率（可選，Cron 表達式，例如 "0 0 * * *"）
    
    注意：如果更新 stock_pool_id，系統會自動重新取得股票池的 symbols 並更新 snapshot。
    
    - **monitor_config_id**: 監督設定 ID（必填）
    - **symbols**: 股票代碼列表（可選）
    - **stock_pool_id**: 股票池 ID（可選）
    - **execution_frequency**: 執行頻率（可選，Cron 表達式）
    """
    logger.api_info("PUT", "/monitor-configs")
    
    # 呼叫 Use Case
    result = use_case.execute(input_dto)
    
    # 使用 API 回應包裝器
    return api_response_with_logging(result.model_dump(), request)


@router.post(
    "/strategy-monitoring/execution-jobs",
    summary="執行策略監督週期",
    description="執行指定任務的策略監督週期，依監督清單逐一計算 BUY/SELL 訊號並產生警報",
    response_description="執行成功後返回產生的警報數量",
    responses=combine_responses(
        success_response(
            {
                "success": True,
                "alerts_generated": 5
            },
            "執行成功"
        ),
        error_response(404, "AlertNotFoundError", "Strategy monitor task not found", "策略監督任務不存在"),
        error_response(404, "AlertNotFoundError", "Monitor config not found", "監督設定不存在"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
    )
)
@handle_api_errors
async def execute_strategy_monitoring_cycle(
    request: Request,
    input_dto: ExecuteStrategyMonitoringCycleInputDTO,
    use_case: ExecuteStrategyMonitoringCycleUseCase = Depends(get_execute_strategy_monitoring_cycle_use_case)
):
    """
    執行策略監督週期
    
    執行指定任務的策略監督週期。系統會依監督清單（symbols 或 snapshot_stock_pool_symbols）逐一計算 BUY/SELL 訊號，
    產生警報並寫入日誌，最後批次推送通知。
    
    執行時需要提供：
    - **task_id**: 任務 ID（必填，例如 "task-abc-123"）
    
    執行流程：
    1. 依 task_id 取得 StrategyMonitorTask
    2. 讀取 MonitorConfig
    3. 使用 snapshotStockPoolSymbols 或 symbols 作為監督清單
    4. 依清單逐一計算 BUY / SELL
    5. 大量訊號 → 使用 BatchPushAlertNotification
    6. 寫入 AlertLog
    7. 回傳 alerts_generated
    
    - **task_id**: 任務 ID（必填）
    """
    logger.api_info("POST", "/strategy-monitoring/execution-jobs")
    
    # 呼叫 Use Case
    result = use_case.execute(input_dto)
    
    # 使用 API 回應包裝器
    return api_response_with_logging(result.model_dump(), request)


@router.post(
    "/strategy-monitoring/buy-signal-jobs",
    summary="評估買入訊號",
    description="評估指定策略對特定股票是否產生買入訊號",
    response_description="評估成功後返回策略訊號（如果有）",
    responses=combine_responses(
        success_response(
            {
                "signal": {
                    "strategy_id": "strategy-001",
                    "symbol": "AAPL",
                    "signal_type": "BUY",
                    "timestamp": "2024-01-15T10:30:00"
                }
            },
            "評估成功（有訊號）"
        ),
        success_response(
            {
                "signal": None
            },
            "評估成功（無訊號）"
        ),
        error_response(422, "AlertValidationError", "Invalid evaluation parameters", "評估參數驗證失敗"),
        error_response(422, "AlertOperationError", "Evaluate buy signal operation failed", "評估買入訊號操作失敗"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
    )
)
@handle_api_errors
async def evaluate_buy_signal(
    request: Request,
    input_dto: EvaluateBuySignalInputDTO,
    use_case: EvaluateBuySignalUseCase = Depends(get_evaluate_buy_signal_use_case)
):
    """
    評估買入訊號
    
    評估指定策略對特定股票是否產生買入訊號。系統會向策略語言模組取得 parsed operator tree，
    填入技術指標和 derived fields，執行運算並判斷是否產生 BUY 訊號。
    
    評估時需要提供：
    - **strategy_id**: 策略 ID（必填，例如 "strategy-001"）
    - **symbol**: 股票代碼（必填，例如 "AAPL"）
    
    評估流程：
    1. 向策略語言模組取得 parsed operator tree
    2. 填入技術指標 / derived fields
    3. 執行運算並判斷 BUY
    4. 若成立 → 回傳 StrategySignal
    
    - **strategy_id**: 策略 ID（必填）
    - **symbol**: 股票代碼（必填）
    """
    logger.api_info("POST", "/strategy-monitoring/buy-signal-jobs")
    
    # 呼叫 Use Case
    result = use_case.execute(input_dto)
    
    # 使用 API 回應包裝器
    return api_response_with_logging(result.model_dump(), request)


@router.post(
    "/strategy-monitoring/sell-signal-jobs",
    summary="評估賣出訊號",
    description="評估指定策略對特定股票是否產生賣出訊號",
    response_description="評估成功後返回策略訊號（如果有）",
    responses=combine_responses(
        success_response(
            {
                "signal": {
                    "strategy_id": "strategy-001",
                    "symbol": "AAPL",
                    "signal_type": "SELL",
                    "timestamp": "2024-01-15T10:30:00"
                }
            },
            "評估成功（有訊號）"
        ),
        success_response(
            {
                "signal": None
            },
            "評估成功（無訊號）"
        ),
        error_response(422, "AlertValidationError", "Invalid evaluation parameters", "評估參數驗證失敗"),
        error_response(422, "AlertOperationError", "Evaluate sell signal operation failed", "評估賣出訊號操作失敗"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
    )
)
@handle_api_errors
async def evaluate_sell_signal(
    request: Request,
    input_dto: EvaluateSellSignalInputDTO,
    use_case: EvaluateSellSignalUseCase = Depends(get_evaluate_sell_signal_use_case)
):
    """
    評估賣出訊號
    
    評估指定策略對特定股票是否產生賣出訊號。系統會向策略語言模組取得 parsed operator tree，
    填入技術指標和 derived fields，執行運算並判斷是否產生 SELL 訊號。
    
    評估時需要提供：
    - **strategy_id**: 策略 ID（必填，例如 "strategy-001"）
    - **symbol**: 股票代碼（必填，例如 "AAPL"）
    
    評估流程：
    1. 向策略語言模組取得 parsed operator tree
    2. 填入技術指標 / derived fields
    3. 執行運算並判斷 SELL
    4. 若成立 → 回傳 StrategySignal
    
    - **strategy_id**: 策略 ID（必填）
    - **symbol**: 股票代碼（必填）
    """
    logger.api_info("POST", "/strategy-monitoring/sell-signal-jobs")
    
    # 呼叫 Use Case
    result = use_case.execute(input_dto)
    
    # 使用 API 回應包裝器
    return api_response_with_logging(result.model_dump(), request)


@router.post(
    "/alert-logs/creation-jobs",
    summary="寫入警報日誌",
    description="將策略訊號寫入警報日誌，包含價格資訊",
    response_description="寫入成功後返回成功狀態",
    responses=combine_responses(
        success_response(
            {
                "success": True
            },
            "寫入成功"
        ),
        error_response(422, "AlertValidationError", "Invalid alert log data", "警報日誌資料不合法"),
        error_response(422, "AlertValidationError", "Invalid signal type", "訊號類型格式不正確"),
        error_response(422, "AlertValidationError", "Invalid price", "股票價格必須大於 0"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
    )
)
@handle_api_errors
async def write_alert_log(
    request: Request,
    input_dto: WriteAlertLogInputDTO,
    use_case: WriteAlertLogUseCase = Depends(get_write_alert_log_use_case)
):
    """
    寫入警報日誌
    
    將策略訊號寫入警報日誌，包含價格資訊。警報日誌用於記錄所有產生的警報，供後續查詢和分析使用。
    
    寫入時需要提供：
    - **alert_id**: 警報 ID（可選，如果不提供則由系統生成）
    - **monitor_config_id**: 監督設定 ID（必填，例如 "monitor-config-abc-123"）
    - **strategy_id**: 策略 ID（必填，例如 "strategy-001"）
    - **symbol**: 股票代碼（必填，例如 "AAPL"）
    - **signal_type**: 訊號類型（必填，"BUY" 或 "SELL"）
    - **timestamp**: 時間戳（必填，例如 "2024-01-15T10:30:00"）
    - **price**: 股票價格（必填，必須大於 0，例如 150.50）
    
    - **alert_id**: 警報 ID（可選）
    - **monitor_config_id**: 監督設定 ID（必填）
    - **strategy_id**: 策略 ID（必填）
    - **symbol**: 股票代碼（必填）
    - **signal_type**: 訊號類型（必填，"BUY" 或 "SELL"）
    - **timestamp**: 時間戳（必填）
    - **price**: 股票價格（必填，必須大於 0）
    """
    logger.api_info("POST", "/alert-logs/creation-jobs")
    
    # 呼叫 Use Case
    result = use_case.execute(input_dto)
    
    # 使用 API 回應包裝器
    return api_response_with_logging(result.model_dump(), request)


@router.post(
    "/alerts/notification-jobs",
    summary="推送警報通知",
    description="推送單筆警報通知給使用者",
    response_description="推送成功後返回成功狀態",
    responses=combine_responses(
        success_response(
            {
                "success": True
            },
            "推送成功"
        ),
        error_response(422, "AlertValidationError", "Invalid notification data", "通知資料驗證失敗"),
        error_response(422, "AlertOperationError", "Push notification operation failed", "推送通知操作失敗"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
    )
)
@handle_api_errors
async def push_alert_notification(
    request: Request,
    input_dto: PushAlertNotificationInputDTO,
    use_case: PushAlertNotificationUseCase = Depends(get_push_alert_notification_use_case)
):
    """
    推送警報通知
    
    推送單筆警報通知給使用者。通知包含策略訊號、股票代碼、價格等資訊。
    
    推送時需要提供：
    - **monitor_config_id**: 監督設定 ID（必填，例如 "monitor-config-abc-123"）
    - **strategy_id**: 策略 ID（必填，例如 "strategy-001"）
    - **symbol**: 股票代碼（必填，例如 "AAPL"）
    - **signal_type**: 訊號類型（必填，"BUY" 或 "SELL"）
    - **message**: 通知訊息（必填，例如 "價格突破阻力位"）
    - **price**: 股票價格（必填，必須大於 0，例如 150.50）
    
    - **monitor_config_id**: 監督設定 ID（必填）
    - **strategy_id**: 策略 ID（必填）
    - **symbol**: 股票代碼（必填）
    - **signal_type**: 訊號類型（必填，"BUY" 或 "SELL"）
    - **message**: 通知訊息（必填）
    - **price**: 股票價格（必填，必須大於 0）
    """
    logger.api_info("POST", "/alerts/notification-jobs")
    
    # 呼叫 Use Case
    result = use_case.execute(input_dto)
    
    # 使用 API 回應包裝器
    return api_response_with_logging(result.model_dump(), request)


@router.post(
    "/alerts/batch-notification-jobs",
    summary="批次推送警報通知",
    description="批次推送多筆警報通知給使用者，減少推送瓶頸",
    response_description="批次推送成功後返回成功狀態",
    responses=combine_responses(
        success_response(
            {
                "success": True
            },
            "批次推送成功"
        ),
        error_response(422, "AlertValidationError", "Notification list cannot be empty", "通知列表不可為空"),
        error_response(422, "AlertValidationError", "Invalid notification data", "通知資料驗證失敗"),
        error_response(422, "AlertOperationError", "Batch push notification operation failed", "批次推送通知操作失敗"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
    )
)
@handle_api_errors
async def batch_push_alert_notification(
    request: Request,
    input_dto: BatchPushAlertNotificationInputDTO,
    use_case: BatchPushAlertNotificationUseCase = Depends(get_batch_push_alert_notification_use_case)
):
    """
    批次推送警報通知
    
    批次推送多筆警報通知給使用者，減少推送瓶頸。適用於大量訊號產生的場景。
    
    批次推送時需要提供：
    - **notifications**: 警報通知列表（必填，至少包含一筆通知）
    
    每筆通知包含：
    - **monitor_config_id**: 監督設定 ID（必填）
    - **strategy_id**: 策略 ID（必填）
    - **symbol**: 股票代碼（必填）
    - **signal_type**: 訊號類型（必填，"BUY" 或 "SELL"）
    - **message**: 通知訊息（必填）
    - **price**: 股票價格（必填，必須大於 0）
    
    - **notifications**: 警報通知列表（必填，至少包含一筆通知）
    """
    logger.api_info("POST", "/alerts/batch-notification-jobs")
    
    # 呼叫 Use Case
    result = use_case.execute(input_dto)
    
    # 使用 API 回應包裝器
    return api_response_with_logging(result.model_dump(), request)

