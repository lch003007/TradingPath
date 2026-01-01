"""
routes.py - UserPortfolio API Routes
提供 UserPortfolio Context 的 API 端點
"""

from fastapi import APIRouter, Request, Depends, Query
from typing import Optional

from src.contexts.user_portfolio.app import (
    ManageStrategyPositionUseCase,
    ProvidePositionSnapshotUseCase,
    ManageStrategyPositionInputDTO,
    ManageStrategyPositionOutputDTO,
    ProvidePositionSnapshotInputDTO,
    ProvidePositionSnapshotOutputDTO,
)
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
def get_strategy_position_repository() -> SqlStrategyPositionRepository:
    """取得 StrategyPosition Repository 依賴"""
    return SqlStrategyPositionRepository()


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
    "/strategy-positions/manage-jobs",
    summary="管理策略持倉",
    description="建立或更新使用者在某策略下的持倉資料",
    response_description="管理成功後返回最新持倉資料",
    responses=combine_responses(
        success_response(
            {
                "position": {
                    "position_id": 1,
                    "strategy_id": 1,
                    "user_id": 1,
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
    - **position_id**: 持倉 ID（選填，若提供則更新，否則建立，例如 1）
    - **strategy_id**: 策略 ID（必填，例如 1）
    - **user_id**: 使用者 ID（必填，例如 1）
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
                    "strategy_id": 1,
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
    strategy_id: int = Query(..., gt=0, description="策略 ID（整數）", example=1),
    user_id: int = Query(..., gt=0, description="使用者 ID（必須為正整數）", example=1),
    symbol: str = Query(..., description="股票代碼", example="AAPL"),
    use_case: ProvidePositionSnapshotUseCase = Depends(get_provide_position_snapshot_use_case)
):
    """
    取得持倉快照
    
    取得使用者在某策略下的持倉快照。快照包含持倉的基本資訊、價值和建立時間，供回測或監督使用。
    
    查詢參數：
    - **strategy_id**: 策略 ID（必填，例如 1）
    - **user_id**: 使用者 ID（必填，必須為正整數，例如 1）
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

