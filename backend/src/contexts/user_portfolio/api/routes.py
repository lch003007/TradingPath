"""
routes.py - UserPortfolio API Routes
提供 UserPortfolio Context 的 API 端點
"""

from fastapi import APIRouter, Request, Depends, Query
from typing import Optional

from src.contexts.user_portfolio.app import (
    InitializeUserCapitalPoolUseCase,
    UpdateCapitalPoolBalanceUseCase,
    ManageStrategyPositionUseCase,
    ProvidePositionSnapshotUseCase,
    InitializeUserCapitalPoolInputDTO,
    InitializeUserCapitalPoolOutputDTO,
    UpdateCapitalPoolBalanceInputDTO,
    UpdateCapitalPoolBalanceOutputDTO,
    ManageStrategyPositionInputDTO,
    ManageStrategyPositionOutputDTO,
    ProvidePositionSnapshotInputDTO,
    ProvidePositionSnapshotOutputDTO,
)
from src.contexts.user_portfolio.infra.repositories.sql_user_capital_pool_repository import SqlUserCapitalPoolRepository
from src.contexts.user_portfolio.infra.repositories.sql_strategy_position_repository import SqlStrategyPositionRepository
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
    tags=["使用者投資組合管理"],
    responses=error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
)


# 依賴注入函數
def get_user_capital_pool_repository() -> SqlUserCapitalPoolRepository:
    """取得 UserCapitalPool Repository 依賴"""
    return SqlUserCapitalPoolRepository()


def get_strategy_position_repository() -> SqlStrategyPositionRepository:
    """取得 StrategyPosition Repository 依賴"""
    return SqlStrategyPositionRepository()


def get_initialize_user_capital_pool_use_case(
    user_capital_pool_repository: SqlUserCapitalPoolRepository = Depends(get_user_capital_pool_repository)
) -> InitializeUserCapitalPoolUseCase:
    """取得 InitializeUserCapitalPoolUseCase 依賴"""
    return InitializeUserCapitalPoolUseCase(
        user_capital_pool_repository=user_capital_pool_repository
    )


def get_update_capital_pool_balance_use_case(
    user_capital_pool_repository: SqlUserCapitalPoolRepository = Depends(get_user_capital_pool_repository)
) -> UpdateCapitalPoolBalanceUseCase:
    """取得 UpdateCapitalPoolBalanceUseCase 依賴"""
    return UpdateCapitalPoolBalanceUseCase(
        user_capital_pool_repository=user_capital_pool_repository
    )


def get_manage_strategy_position_use_case(
    strategy_position_repository: SqlStrategyPositionRepository = Depends(get_strategy_position_repository)
) -> ManageStrategyPositionUseCase:
    """取得 ManageStrategyPositionUseCase 依賴"""
    return ManageStrategyPositionUseCase(
        strategy_position_repository=strategy_position_repository
    )


def get_provide_position_snapshot_use_case(
    strategy_position_repository: SqlStrategyPositionRepository = Depends(get_strategy_position_repository)
) -> ProvidePositionSnapshotUseCase:
    """取得 ProvidePositionSnapshotUseCase 依賴"""
    return ProvidePositionSnapshotUseCase(
        strategy_position_repository=strategy_position_repository,
        market_data_service=None  # 可選的市場資料服務，目前不使用
    )


@router.post(
    "/capital-pools/init-jobs",
    summary="初始化使用者資金池",
    description="為指定使用者建立新的資金池，用於策略、回測與監督中共用資金",
    response_description="初始化成功後返回資金池 ID",
    responses=combine_responses(
        success_response(
            {
                "pool_id": "pool-abc-123",
                "success": True
            },
            "初始化成功"
        ),
        error_response(422, "UserPortfolioValidationError", "User already has a capital pool", "使用者已有資金池"),
        error_response(422, "UserPortfolioValidationError", "Invalid capital pool data", "資金池資料不合法"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
    )
)
@handle_api_errors
async def initialize_user_capital_pool(
    request: Request,
    input_dto: InitializeUserCapitalPoolInputDTO,
    use_case: InitializeUserCapitalPoolUseCase = Depends(get_initialize_user_capital_pool_use_case)
):
    """
    初始化使用者資金池
    
    為指定使用者建立新的資金池。資金池用於策略、回測與監督中共用資金。
    
    建立時需要提供：
    - **user_id**: 使用者 ID（必填，例如 "user-001"）
    - **initial_capital**: 初始資金（必填，必須大於 0，例如 100000.0）
    
    系統會驗證使用者是否已有資金池，並確保初始資金為正數。
    
    - **user_id**: 使用者 ID（必填）
    - **initial_capital**: 初始資金（必填，必須大於 0）
    """
    logger.api_info("POST", "/capital-pools/init-jobs")
    
    # 呼叫 Use Case
    result = use_case.execute(input_dto)
    
    # 使用 API 回應包裝器
    return api_response_with_logging(result.model_dump(), request)


@router.post(
    "/capital-pools/balance-jobs",
    summary="更新資金池餘額",
    description="調整使用者資金池的可用資金，支援增加或減少資金",
    response_description="更新成功後返回最新可用資金",
    responses=combine_responses(
        success_response(
            {
                "success": True,
                "available_capital": 105000.0
            },
            "更新成功"
        ),
        error_response(404, "UserPortfolioNotFoundError", "Capital pool not found", "資金池不存在"),
        error_response(422, "UserPortfolioValidationError", "Insufficient balance", "餘額不足"),
        error_response(422, "UserPortfolioValidationError", "Invalid balance adjustment", "餘額調整不合法"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
    )
)
@handle_api_errors
async def update_capital_pool_balance(
    request: Request,
    input_dto: UpdateCapitalPoolBalanceInputDTO,
    use_case: UpdateCapitalPoolBalanceUseCase = Depends(get_update_capital_pool_balance_use_case)
):
    """
    更新資金池餘額
    
    調整使用者資金池的可用資金。可以增加資金（正數）或減少資金（負數）。
    
    更新時需要提供：
    - **pool_id**: 資金池 ID（必填，例如 "pool-abc-123"）
    - **adjust_amount**: 調整金額（必填，正數為增加，負數為減少，例如 5000.0 或 -2000.0）
    
    系統會驗證資金池是否存在，並確保減少資金時不會導致餘額為負數。
    
    - **pool_id**: 資金池 ID（必填）
    - **adjust_amount**: 調整金額（必填，正數為增加，負數為減少）
    """
    logger.api_info("POST", "/capital-pools/balance-jobs")
    
    # 呼叫 Use Case
    result = use_case.execute(input_dto)
    
    # 使用 API 回應包裝器
    return api_response_with_logging(result.model_dump(), request)


@router.post(
    "/strategy-positions/manage-jobs",
    summary="管理策略持倉",
    description="建立或更新使用者在某策略下的持倉資料",
    response_description="管理成功後返回最新持倉資料",
    responses=combine_responses(
        success_response(
            {
                "position": {
                    "position_id": "pos-xyz-456",
                    "strategy_id": "strategy-001",
                    "user_id": "user-001",
                    "symbol": "AAPL",
                    "quantity": 100.0,
                    "avg_price": 150.0
                }
            },
            "管理成功"
        ),
        error_response(404, "UserPortfolioNotFoundError", "Position not found", "持倉不存在"),
        error_response(422, "UserPortfolioValidationError", "Position data mismatch", "持倉資料不匹配"),
        error_response(422, "UserPortfolioValidationError", "Invalid position data", "持倉資料不合法"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
    )
)
@handle_api_errors
async def manage_strategy_position(
    request: Request,
    input_dto: ManageStrategyPositionInputDTO,
    use_case: ManageStrategyPositionUseCase = Depends(get_manage_strategy_position_use_case)
):
    """
    管理策略持倉
    
    建立或更新使用者在某策略下的持倉資料。如果提供 position_id 則更新現有持倉，否則建立新持倉。
    
    建立或更新時需要提供：
    - **position_id**: 持倉 ID（選填，若提供則更新，否則建立，例如 "pos-xyz-456"）
    - **strategy_id**: 策略 ID（必填，例如 "strategy-001"）
    - **user_id**: 使用者 ID（必填，例如 "user-001"）
    - **symbol**: 股票代碼（必填，例如 "AAPL"）
    - **quantity**: 持倉數量（必填，必須大於等於 0，例如 100.0）
    - **avg_price**: 平均價格（必填，必須大於等於 0，例如 150.0）
    
    系統會驗證持倉資料的合法性，並確保更新時持倉資訊匹配。
    
    - **position_id**: 持倉 ID（選填）
    - **strategy_id**: 策略 ID（必填）
    - **user_id**: 使用者 ID（必填）
    - **symbol**: 股票代碼（必填）
    - **quantity**: 持倉數量（必填，必須大於等於 0）
    - **avg_price**: 平均價格（必填，必須大於等於 0）
    """
    logger.api_info("POST", "/strategy-positions/manage-jobs")
    
    # 呼叫 Use Case
    result = use_case.execute(input_dto)
    
    # 使用 API 回應包裝器
    return api_response_with_logging(result.model_dump(), request)


@router.get(
    "/strategy-positions/snapshots",
    summary="取得持倉快照",
    description="取得使用者在某策略下的持倉快照，供回測或監督使用",
    response_description="取得成功後返回持倉快照資料",
    responses=combine_responses(
        success_response(
            {
                "snapshot": {
                    "strategy_id": "strategy-001",
                    "symbol": "AAPL",
                    "quantity": 100.0,
                    "avg_price": 150.0,
                    "value": 15000.0,
                    "fetched_at": "2024-01-15T10:30:00Z"
                }
            },
            "取得成功"
        ),
        error_response(404, "UserPortfolioNotFoundError", "Position not found", "持倉不存在"),
        error_response(404, "UserPortfolioNotFoundError", "Position does not belong to user", "持倉不屬於該使用者"),
        error_response(422, "UserPortfolioValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
    )
)
@handle_api_errors
async def provide_position_snapshot(
    request: Request,
    strategy_id: str = Query(..., description="策略 ID", example="strategy-001"),
    user_id: str = Query(..., description="使用者 ID", example="user-001"),
    symbol: str = Query(..., description="股票代碼", example="AAPL"),
    use_case: ProvidePositionSnapshotUseCase = Depends(get_provide_position_snapshot_use_case)
):
    """
    取得持倉快照
    
    取得使用者在某策略下的持倉快照。快照包含持倉的基本資訊、價值和建立時間，供回測或監督使用。
    
    查詢參數：
    - **strategy_id**: 策略 ID（必填，例如 "strategy-001"）
    - **user_id**: 使用者 ID（必填，例如 "user-001"）
    - **symbol**: 股票代碼（必填，例如 "AAPL"）
    
    快照資訊包括：
    - **strategy_id**: 策略 ID
    - **symbol**: 股票代碼
    - **quantity**: 持倉數量
    - **avg_price**: 平均價格
    - **value**: 持倉價值（使用平均價格或最新市場價格計算）
    - **fetched_at**: 快照建立時間
    
    - **strategy_id**: 策略 ID（必填，查詢參數）
    - **user_id**: 使用者 ID（必填，查詢參數）
    - **symbol**: 股票代碼（必填，查詢參數）
    """
    logger.api_info("GET", "/strategy-positions/snapshots")
    
    # 建立輸入 DTO
    input_dto = ProvidePositionSnapshotInputDTO(
        strategy_id=strategy_id,
        user_id=user_id,
        symbol=symbol
    )
    
    # 呼叫 Use Case
    result = use_case.execute(input_dto)
    
    # 使用 API 回應包裝器
    return api_response_with_logging(result.model_dump(), request)

