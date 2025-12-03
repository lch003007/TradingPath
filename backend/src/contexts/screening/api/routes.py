"""
routes.py - Screening API Routes
提供 Screening Context 的 API 端點
"""

from fastapi import APIRouter, Request, Depends, Query
from typing import Optional

from src.contexts.screening.app import (
    ExecuteQuickSelectionUseCase,
    ExecuteStrategyStockSelectionUseCase,
    ApplyUserStockPoolUseCase,
    GenerateSelectionResultUseCase,
    SaveUserSelectionRecordUseCase,
    GetUserSelectionRecordUseCase,
    GetUserSelectionHistoryUseCase,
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
from src.contexts.screening.infra.repositories.sql_user_stock_pool_repository import SqlUserStockPoolRepository
from src.contexts.screening.infra.repositories.sql_stock_selection_result_repository import SqlStockSelectionResultRepository
from src.contexts.screening.infra.adapters.market_data_adapter import MarketDataAdapter
from src.contexts.screening.infra.adapters.strategy_language_adapter import StrategyLanguageAdapter
from src.contexts.screening.infra.adapters.user_stock_pool_adapter import UserStockPoolAdapter
from src.shared.api.api_wrapper import api_response_with_logging
from src.shared.api.responses import (
    success_response,
    error_response,
    combine_responses,
)
from src.core.logger.logger import logger


# 創建路由器
router = APIRouter(
    prefix="/stock-selections",
    tags=["選股管理"],
    responses=error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
)


# 依賴注入函數
def get_user_stock_pool_repository() -> SqlUserStockPoolRepository:
    """取得 UserStockPool Repository 依賴"""
    return SqlUserStockPoolRepository()


def get_stock_selection_result_repository() -> SqlStockSelectionResultRepository:
    """取得 StockSelectionResult Repository 依賴"""
    return SqlStockSelectionResultRepository()


def get_market_data_service() -> MarketDataAdapter:
    """取得 MarketData Service 依賴"""
    return MarketDataAdapter()


def get_strategy_language_service() -> StrategyLanguageAdapter:
    """取得 StrategyLanguage Service 依賴"""
    return StrategyLanguageAdapter()


def get_user_stock_pool_service() -> UserStockPoolAdapter:
    """取得 UserStockPool Service 依賴"""
    return UserStockPoolAdapter()


def get_execute_quick_selection_use_case(
    market_data_service: MarketDataAdapter = Depends(get_market_data_service)
) -> ExecuteQuickSelectionUseCase:
    """取得 ExecuteQuickSelectionUseCase 依賴"""
    return ExecuteQuickSelectionUseCase(
        market_data_service=market_data_service
    )


def get_execute_strategy_stock_selection_use_case(
    market_data_service: MarketDataAdapter = Depends(get_market_data_service),
    strategy_language_service: StrategyLanguageAdapter = Depends(get_strategy_language_service)
) -> ExecuteStrategyStockSelectionUseCase:
    """取得 ExecuteStrategyStockSelectionUseCase 依賴"""
    return ExecuteStrategyStockSelectionUseCase(
        market_data_service=market_data_service,
        strategy_language_service=strategy_language_service
    )


def get_apply_user_stock_pool_use_case(
    user_stock_pool_service: UserStockPoolAdapter = Depends(get_user_stock_pool_service)
) -> ApplyUserStockPoolUseCase:
    """取得 ApplyUserStockPoolUseCase 依賴"""
    return ApplyUserStockPoolUseCase(
        user_stock_pool_service=user_stock_pool_service
    )


def get_generate_selection_result_use_case() -> GenerateSelectionResultUseCase:
    """取得 GenerateSelectionResultUseCase 依賴"""
    return GenerateSelectionResultUseCase()


def get_save_user_selection_record_use_case(
    stock_selection_result_repository: SqlStockSelectionResultRepository = Depends(get_stock_selection_result_repository)
) -> SaveUserSelectionRecordUseCase:
    """取得 SaveUserSelectionRecordUseCase 依賴"""
    return SaveUserSelectionRecordUseCase(
        stock_selection_result_repository=stock_selection_result_repository
    )


def get_get_user_selection_record_use_case(
    stock_selection_result_repository: SqlStockSelectionResultRepository = Depends(get_stock_selection_result_repository)
) -> GetUserSelectionRecordUseCase:
    """取得 GetUserSelectionRecordUseCase 依賴"""
    return GetUserSelectionRecordUseCase(
        stock_selection_result_repository=stock_selection_result_repository
    )


def get_get_user_selection_history_use_case(
    stock_selection_result_repository: SqlStockSelectionResultRepository = Depends(get_stock_selection_result_repository)
) -> GetUserSelectionHistoryUseCase:
    """取得 GetUserSelectionHistoryUseCase 依賴"""
    return GetUserSelectionHistoryUseCase(
        stock_selection_result_repository=stock_selection_result_repository
    )


@router.post(
    "/quick-jobs",
    summary="執行快速選股",
    description="根據篩選條件執行快速選股，返回符合條件的股票代碼列表",
    response_description="執行成功後返回符合條件的股票代碼列表",
    responses=combine_responses(
        success_response(
            {
                "symbols": ["AAPL", "MSFT", "GOOGL"]
            },
            "執行成功"
        ),
        error_response(422, "ScreeningValidationError", "Invalid filters", "篩選條件不合法"),
        error_response(422, "ScreeningOperationError", "Quick selection operation failed", "快速選股操作失敗"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
    )
)
async def execute_quick_selection(
    request: Request,
    input_dto: ExecuteQuickSelectionInputDTO,
    use_case: ExecuteQuickSelectionUseCase = Depends(get_execute_quick_selection_use_case)
):
    """
    執行快速選股
    
    根據篩選條件執行快速選股，使用 MarketDataService 取得股票宇宙並進行條件比對。
    
    輸入參數：
    - **filters**: 篩選條件字典（必填），例如：
        {
            "min_price": 10.0,
            "max_price": 100.0,
            "min_volume": 1000000,
            "sector": "Technology"
        }
    
    返回結果：
    - **symbols**: 符合條件的股票代碼列表
    
    - **filters**: 篩選條件字典（必填）
    """
    try:
        logger.api_info("POST", "/stock-selections/quick-jobs")
        
        # 呼叫 Use Case
        result = use_case.execute(input_dto)
        
        # 使用 API 回應包裝器
        return api_response_with_logging(result.model_dump(), request)
        
    except Exception as e:
        logger.api_error("ExecuteQuickSelectionError", str(e))
        return api_response_with_logging(e, request)


@router.post(
    "/strategy-jobs",
    summary="執行策略選股",
    description="根據策略 ID 和參數執行策略選股，返回符合策略條件的股票代碼列表",
    response_description="執行成功後返回符合策略條件的股票代碼列表",
    responses=combine_responses(
        success_response(
            {
                "symbols": ["AAPL", "MSFT", "GOOGL", "AMZN"]
            },
            "執行成功"
        ),
        error_response(422, "ScreeningValidationError", "Invalid strategy parameters", "策略參數不合法"),
        error_response(422, "ScreeningOperationError", "Strategy selection operation failed", "策略選股操作失敗"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
    )
)
async def execute_strategy_stock_selection(
    request: Request,
    input_dto: ExecuteStrategyStockSelectionInputDTO,
    use_case: ExecuteStrategyStockSelectionUseCase = Depends(get_execute_strategy_stock_selection_use_case)
):
    """
    執行策略選股
    
    根據策略 ID 和參數執行策略選股，使用 MarketDataService 取得股票宇宙，
    並逐一呼叫 StrategyLanguageService 評估策略對股票的適用性。
    
    輸入參數：
    - **strategy_id**: 策略 ID（必填，例如 "strategy-001"）
    - **parameters**: 策略參數字典（選填，預設為空字典），例如：
        {
            "min_score": 0.7,
            "max_positions": 10,
            "risk_level": "medium"
        }
    
    返回結果：
    - **symbols**: 符合策略條件的股票代碼列表
    
    - **strategy_id**: 策略 ID（必填）
    - **parameters**: 策略參數字典（選填）
    """
    try:
        logger.api_info("POST", "/stock-selections/strategy-jobs")
        
        # 呼叫 Use Case
        result = use_case.execute(input_dto)
        
        # 使用 API 回應包裝器
        return api_response_with_logging(result.model_dump(), request)
        
    except Exception as e:
        logger.api_error("ExecuteStrategyStockSelectionError", str(e))
        return api_response_with_logging(e, request)


# 創建使用者股票池路由器（使用不同的 prefix）
user_stock_pool_router = APIRouter(
    prefix="/user-stock-pools",
    tags=["使用者股票池管理"],
    responses=error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
)


@user_stock_pool_router.post(
    "/apply-jobs",
    summary="套用使用者股票池",
    description="套用使用者股票池策略到選股結果，支援交集、過濾、優先三種模式",
    response_description="套用成功後返回套用後的股票代碼列表",
    responses=combine_responses(
        success_response(
            {
                "symbols": ["AAPL", "MSFT"]
            },
            "套用成功"
        ),
        error_response(404, "ScreeningNotFoundError", "User stock pool not found", "使用者股票池不存在"),
        error_response(422, "ScreeningValidationError", "Invalid application mode or data", "套用模式或資料不合法"),
        error_response(422, "ScreeningOperationError", "Apply user stock pool operation failed", "套用使用者股票池操作失敗"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
    )
)
async def apply_user_stock_pool(
    request: Request,
    input_dto: ApplyUserStockPoolInputDTO,
    use_case: ApplyUserStockPoolUseCase = Depends(get_apply_user_stock_pool_use_case)
):
    """
    套用使用者股票池
    
    套用使用者股票池策略到選股結果，支援三種套用模式：
    - **INTERSECTION**: 交集模式（只保留同時在選股結果和股票池中的股票）
    - **FILTER**: 過濾模式（只保留在股票池中的選股結果）
    - **PRIORITY**: 優先模式（優先使用股票池中的股票，如果股票池為空則使用選股結果）
    
    輸入參數：
    - **user_id**: 使用者 ID（必填，例如 "user-001"）
    - **pool_id**: 股票池 ID（必填，例如 "pool-001"）
    - **symbols**: 選股結果股票代碼列表（必填，例如 ["AAPL", "MSFT", "GOOGL"]）
    - **mode**: 套用模式（必填，'INTERSECTION'、'FILTER' 或 'PRIORITY'）
    
    返回結果：
    - **symbols**: 套用股票池策略後的股票代碼列表
    
    - **user_id**: 使用者 ID（必填）
    - **pool_id**: 股票池 ID（必填）
    - **symbols**: 選股結果股票代碼列表（必填）
    - **mode**: 套用模式（必填）
    """
    try:
        logger.api_info("POST", "/user-stock-pools/apply-jobs")
        
        # 呼叫 Use Case
        result = use_case.execute(input_dto)
        
        # 使用 API 回應包裝器
        return api_response_with_logging(result.model_dump(), request)
        
    except Exception as e:
        logger.api_error("ApplyUserStockPoolError", str(e))
        return api_response_with_logging(e, request)


@router.post(
    "/generation-jobs",
    summary="生成選股結果",
    description="生成選股結果實體（不存庫），用於後續處理或儲存",
    response_description="生成成功後返回選股結果資料",
    responses=combine_responses(
        success_response(
            {
                "selection_result": {
                    "selection_id": "selection-001",
                    "user_id": "user-001",
                    "type": "QUICK",
                    "symbols": ["AAPL", "MSFT", "GOOGL"],
                    "generated_at": "2024-01-15T10:30:00"
                }
            },
            "生成成功"
        ),
        error_response(422, "ScreeningValidationError", "Invalid selection result data", "選股結果資料不合法"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
    )
)
async def generate_selection_result(
    request: Request,
    input_dto: GenerateSelectionResultInputDTO,
    use_case: GenerateSelectionResultUseCase = Depends(get_generate_selection_result_use_case)
):
    """
    生成選股結果
    
    生成選股結果實體（不存庫），用於後續處理或儲存。生成的選股結果包含唯一的 selection_id 和生成時間。
    
    輸入參數：
    - **user_id**: 使用者 ID（必填，例如 "user-001"）
    - **type**: 選股結果類型（必填，'QUICK'、'STRATEGY'、'SMART' 或 'AI'）
    - **symbols**: 股票代碼列表（必填，必須非空，例如 ["AAPL", "MSFT", "GOOGL"]）
    
    返回結果：
    - **selection_result**: 選股結果資料，包含：
        - **selection_id**: 選股結果 ID
        - **user_id**: 使用者 ID
        - **type**: 選股結果類型
        - **symbols**: 股票代碼列表
        - **generated_at**: 生成時間
    
    - **user_id**: 使用者 ID（必填）
    - **type**: 選股結果類型（必填）
    - **symbols**: 股票代碼列表（必填）
    """
    try:
        logger.api_info("POST", "/stock-selections/generation-jobs")
        
        # 呼叫 Use Case
        result = use_case.execute(input_dto)
        
        # 使用 API 回應包裝器
        return api_response_with_logging(result.model_dump(), request)
        
    except Exception as e:
        logger.api_error("GenerateSelectionResultError", str(e))
        return api_response_with_logging(e, request)


@router.post(
    "/records",
    summary="儲存使用者選股記錄",
    description="將選股結果儲存到資料庫，用於歷史查詢和分析",
    response_description="儲存成功後返回成功狀態",
    responses=combine_responses(
        success_response(
            {
                "success": True
            },
            "儲存成功"
        ),
        error_response(422, "ScreeningValidationError", "Invalid selection record data", "選股記錄資料不合法"),
        error_response(422, "ScreeningOperationError", "Save selection record operation failed", "儲存選股記錄操作失敗"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
    )
)
async def save_user_selection_record(
    request: Request,
    input_dto: SaveUserSelectionRecordInputDTO,
    use_case: SaveUserSelectionRecordUseCase = Depends(get_save_user_selection_record_use_case)
):
    """
    儲存使用者選股記錄
    
    將選股結果儲存到資料庫，用於歷史查詢和分析。儲存前會驗證選股結果的合法性。
    
    輸入參數：
    - **selection_id**: 選股結果 ID（必填，例如 "selection-001"）
    - **user_id**: 使用者 ID（必填，例如 "user-001"）
    - **type**: 選股結果類型（必填，'QUICK'、'STRATEGY'、'SMART' 或 'AI'）
    - **symbols**: 股票代碼列表（必填，必須非空，例如 ["AAPL", "MSFT", "GOOGL"]）
    
    返回結果：
    - **success**: 是否儲存成功
    
    - **selection_id**: 選股結果 ID（必填）
    - **user_id**: 使用者 ID（必填）
    - **type**: 選股結果類型（必填）
    - **symbols**: 股票代碼列表（必填）
    """
    try:
        logger.api_info("POST", "/stock-selections/records")
        
        # 呼叫 Use Case
        result = use_case.execute(input_dto)
        
        # 使用 API 回應包裝器
        return api_response_with_logging(result.model_dump(), request)
        
    except Exception as e:
        logger.api_error("SaveUserSelectionRecordError", str(e))
        return api_response_with_logging(e, request)


@router.get(
    "/records/detail",
    summary="取得使用者選股記錄",
    description="根據選股結果 ID 取得選股記錄的詳細資訊",
    response_description="取得成功後返回選股記錄資料",
    responses=combine_responses(
        success_response(
            {
                "record": {
                    "selection_id": "selection-001",
                    "user_id": "user-001",
                    "type": "QUICK",
                    "symbols": ["AAPL", "MSFT", "GOOGL"],
                    "generated_at": "2024-01-15T10:30:00"
                }
            },
            "取得成功"
        ),
        error_response(404, "ScreeningNotFoundError", "Selection record not found", "選股記錄不存在"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
    )
)
async def get_user_selection_record(
    request: Request,
    selection_id: str = Query(..., description="選股結果 ID", example="selection-001"),
    use_case: GetUserSelectionRecordUseCase = Depends(get_get_user_selection_record_use_case)
):
    """
    取得使用者選股記錄
    
    根據選股結果 ID 取得選股記錄的詳細資訊，包括選股結果類型、股票代碼列表和生成時間。
    
    查詢參數：
    - **selection_id**: 選股結果 ID（必填，例如 "selection-001"）
    
    返回結果：
    - **record**: 選股記錄資料，包含：
        - **selection_id**: 選股結果 ID
        - **user_id**: 使用者 ID
        - **type**: 選股結果類型
        - **symbols**: 股票代碼列表
        - **generated_at**: 生成時間
    
    - **selection_id**: 選股結果 ID（必填，查詢參數）
    """
    try:
        logger.api_info("GET", "/stock-selections/records/detail")
        
        # 建立輸入 DTO
        input_dto = GetUserSelectionRecordInputDTO(selection_id=selection_id)
        
        # 呼叫 Use Case
        result = use_case.execute(input_dto)
        
        # 使用 API 回應包裝器
        return api_response_with_logging(result.model_dump(), request)
        
    except Exception as e:
        logger.api_error("GetUserSelectionRecordError", str(e))
        return api_response_with_logging(e, request)


@router.get(
    "/records/history",
    summary="取得使用者選股歷史",
    description="取得指定使用者的所有選股記錄，按生成時間倒序排列",
    response_description="取得成功後返回選股歷史記錄列表",
    responses=combine_responses(
        success_response(
            {
                "records": [
                    {
                        "selection_id": "selection-001",
                        "user_id": "user-001",
                        "type": "QUICK",
                        "symbols": ["AAPL", "MSFT", "GOOGL"],
                        "generated_at": "2024-01-15T10:30:00"
                    }
                ]
            },
            "取得成功"
        ),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
    )
)
async def get_user_selection_history(
    request: Request,
    user_id: str = Query(..., description="使用者 ID", example="user-001"),
    use_case: GetUserSelectionHistoryUseCase = Depends(get_get_user_selection_history_use_case)
):
    """
    取得使用者選股歷史
    
    取得指定使用者的所有選股記錄，按生成時間倒序排列（最新的在前）。
    如果使用者沒有選股記錄，則返回空列表。
    
    查詢參數：
    - **user_id**: 使用者 ID（必填，例如 "user-001"）
    
    返回結果：
    - **records**: 選股歷史記錄列表（按生成時間倒序），每個記錄包含：
        - **selection_id**: 選股結果 ID
        - **user_id**: 使用者 ID
        - **type**: 選股結果類型
        - **symbols**: 股票代碼列表
        - **generated_at**: 生成時間
    
    - **user_id**: 使用者 ID（必填，查詢參數）
    """
    try:
        logger.api_info("GET", "/stock-selections/records/history")
        
        # 建立輸入 DTO
        input_dto = GetUserSelectionHistoryInputDTO(user_id=user_id)
        
        # 呼叫 Use Case
        result = use_case.execute(input_dto)
        
        # 使用 API 回應包裝器
        return api_response_with_logging(result.model_dump(), request)
        
    except Exception as e:
        logger.api_error("GetUserSelectionHistoryError", str(e))
        return api_response_with_logging(e, request)


# 將使用者股票池路由器加入主路由器
router.include_router(user_stock_pool_router)


