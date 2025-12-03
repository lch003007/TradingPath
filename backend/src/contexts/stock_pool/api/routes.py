"""
routes.py - StockPool API Routes
提供 StockPool Context 的 API 端點
"""

from fastapi import APIRouter, Request, Depends, Query
from typing import Optional

from src.contexts.stock_pool.app import (
    GetDefaultStockPoolUseCase,
    CreateUserStockPoolUseCase,
    UpdateUserStockPoolUseCase,
    DeleteUserStockPoolUseCase,
    ProvideStockPoolSnapshotUseCase,
    GetDefaultStockPoolInputDTO,
    GetDefaultStockPoolOutputDTO,
    CreateUserStockPoolInputDTO,
    CreateUserStockPoolOutputDTO,
    UpdateUserStockPoolInputDTO,
    UpdateUserStockPoolOutputDTO,
    DeleteUserStockPoolInputDTO,
    DeleteUserStockPoolOutputDTO,
    ProvideStockPoolSnapshotInputDTO,
    ProvideStockPoolSnapshotOutputDTO,
)
from src.contexts.stock_pool.infra.repositories.default_stock_pool_repository_impl import SqlDefaultStockPoolRepository
from src.contexts.stock_pool.infra.repositories.user_stock_pool_repository_impl import SqlUserStockPoolRepository
from src.shared.api.api_wrapper import api_response_with_logging
from src.shared.api.responses import (
    success_response,
    error_response,
    combine_responses,
)
from src.core.logger.logger import logger


# 創建路由器
router = APIRouter(
    prefix="/stock-pools",
    tags=["股票池管理"],
    responses=error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
)


# 依賴注入函數
def get_default_stock_pool_repository() -> SqlDefaultStockPoolRepository:
    """取得 DefaultStockPool Repository 依賴"""
    return SqlDefaultStockPoolRepository()


def get_user_stock_pool_repository() -> SqlUserStockPoolRepository:
    """取得 UserStockPool Repository 依賴"""
    return SqlUserStockPoolRepository()


def get_get_default_stock_pool_use_case(
    default_stock_pool_repository: SqlDefaultStockPoolRepository = Depends(get_default_stock_pool_repository)
) -> GetDefaultStockPoolUseCase:
    """取得 GetDefaultStockPoolUseCase 依賴"""
    return GetDefaultStockPoolUseCase(
        default_stock_pool_repository=default_stock_pool_repository
    )


def get_create_user_stock_pool_use_case(
    user_stock_pool_repository: SqlUserStockPoolRepository = Depends(get_user_stock_pool_repository)
) -> CreateUserStockPoolUseCase:
    """取得 CreateUserStockPoolUseCase 依賴"""
    return CreateUserStockPoolUseCase(
        user_stock_pool_repository=user_stock_pool_repository
    )


def get_update_user_stock_pool_use_case(
    user_stock_pool_repository: SqlUserStockPoolRepository = Depends(get_user_stock_pool_repository)
) -> UpdateUserStockPoolUseCase:
    """取得 UpdateUserStockPoolUseCase 依賴"""
    return UpdateUserStockPoolUseCase(
        user_stock_pool_repository=user_stock_pool_repository
    )


def get_delete_user_stock_pool_use_case(
    user_stock_pool_repository: SqlUserStockPoolRepository = Depends(get_user_stock_pool_repository)
) -> DeleteUserStockPoolUseCase:
    """取得 DeleteUserStockPoolUseCase 依賴"""
    return DeleteUserStockPoolUseCase(
        user_stock_pool_repository=user_stock_pool_repository
    )


def get_provide_stock_pool_snapshot_use_case(
    default_stock_pool_repository: SqlDefaultStockPoolRepository = Depends(get_default_stock_pool_repository),
    user_stock_pool_repository: SqlUserStockPoolRepository = Depends(get_user_stock_pool_repository)
) -> ProvideStockPoolSnapshotUseCase:
    """取得 ProvideStockPoolSnapshotUseCase 依賴"""
    return ProvideStockPoolSnapshotUseCase(
        default_stock_pool_repository=default_stock_pool_repository,
        user_stock_pool_repository=user_stock_pool_repository
    )


@router.get(
    "/default",
    summary="取得預設股票池",
    description="根據股票池 ID 取得預設股票池的詳細資訊",
    response_description="取得成功後返回預設股票池資料",
    responses=combine_responses(
        success_response(
            {
                "pool": {
                    "pool_id": "default-pool-001",
                    "name": "上市股票池",
                    "symbols": ["AAPL", "MSFT", "GOOGL"]
                }
            },
            "取得成功"
        ),
        error_response(404, "StockPoolNotFoundError", "Stock pool not found", "股票池不存在"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
    )
)
async def get_default_stock_pool(
    request: Request,
    pool_id: str = Query(..., description="股票池 ID", example="default-pool-001"),
    use_case: GetDefaultStockPoolUseCase = Depends(get_get_default_stock_pool_use_case)
):
    """
    取得預設股票池
    
    根據股票池 ID 取得預設股票池的詳細資訊，包括：
    - **pool_id**: 股票池 ID（必填，例如 "default-pool-001"）
    - **name**: 股票池名稱
    - **symbols**: 股票代碼列表
    
    預設股票池是系統預先定義的股票池，例如：上市股票池、上櫃股票池、ETF 股票池等。
    
    - **pool_id**: 股票池 ID（必填，查詢參數）
    """
    try:
        logger.api_info("GET", "/stock-pools/default")
        
        # 建立輸入 DTO
        input_dto = GetDefaultStockPoolInputDTO(pool_id=pool_id)
        
        # 呼叫 Use Case
        result = use_case.execute(input_dto)
        
        # 使用 API 回應包裝器
        return api_response_with_logging(result.model_dump(), request)
        
    except Exception as e:
        logger.api_error("GetDefaultStockPoolError", str(e))
        return api_response_with_logging(e, request)


@router.post(
    "/user/create-jobs",
    summary="建立使用者股票池",
    description="為指定使用者建立新的自訂股票池",
    response_description="建立成功後返回股票池 ID",
    responses=combine_responses(
        success_response(
            {
                "pool_id": "user-pool-001",
                "success": True
            },
            "建立成功"
        ),
        error_response(422, "StockPoolValidationError", "Invalid stock pool data", "股票池資料不合法"),
        error_response(422, "StockPoolOperationError", "Stock pool operation failed", "股票池操作失敗"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
    )
)
async def create_user_stock_pool(
    request: Request,
    input_dto: CreateUserStockPoolInputDTO,
    use_case: CreateUserStockPoolUseCase = Depends(get_create_user_stock_pool_use_case)
):
    """
    建立使用者股票池
    
    為指定使用者建立新的自訂股票池。使用者股票池可用於回測、選股等功能。
    
    建立時需要提供：
    - **user_id**: 使用者 ID（必填，例如 "user-001"）
    - **name**: 股票池名稱（必填，例如 "我的關注股票"）
    - **symbols**: 股票代碼列表（選填，預設為空列表，例如 ["AAPL", "MSFT", "GOOGL"]）
    
    系統會驗證股票池名稱不能為空，並確保同一使用者不會有重複的股票池名稱。
    
    - **user_id**: 使用者 ID（必填）
    - **name**: 股票池名稱（必填）
    - **symbols**: 股票代碼列表（選填）
    """
    try:
        logger.api_info("POST", "/stock-pools/user/create-jobs")
        
        # 呼叫 Use Case
        result = use_case.execute(input_dto)
        
        # 使用 API 回應包裝器
        return api_response_with_logging(result.model_dump(), request)
        
    except Exception as e:
        logger.api_error("CreateUserStockPoolError", str(e))
        return api_response_with_logging(e, request)


@router.post(
    "/user/update-jobs",
    summary="更新使用者股票池",
    description="更新指定使用者的股票池資訊（名稱或股票代碼列表）",
    response_description="更新成功後返回更新時間",
    responses=combine_responses(
        success_response(
            {
                "success": True,
                "updated_at": "2024-01-15T10:30:00"
            },
            "更新成功"
        ),
        error_response(404, "StockPoolNotFoundError", "Stock pool not found", "股票池不存在"),
        error_response(422, "StockPoolValidationError", "Invalid stock pool data", "股票池資料不合法"),
        error_response(422, "StockPoolOperationError", "Stock pool operation failed", "股票池操作失敗"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
    )
)
async def update_user_stock_pool(
    request: Request,
    input_dto: UpdateUserStockPoolInputDTO,
    use_case: UpdateUserStockPoolUseCase = Depends(get_update_user_stock_pool_use_case)
):
    """
    更新使用者股票池
    
    更新指定使用者的股票池資訊。可以更新股票池名稱或股票代碼列表。
    
    更新時需要提供：
    - **pool_id**: 股票池 ID（必填，例如 "user-pool-001"）
    - **user_id**: 使用者 ID（必填，例如 "user-001"）
    - **name**: 新的股票池名稱（必填，例如 "更新後的股票池名稱"）
    - **symbols**: 新的股票代碼列表（必填，例如 ["AAPL", "MSFT", "GOOGL", "AMZN"]）
    
    系統會驗證股票池是否存在且屬於該使用者，並確保更新後的資料符合業務規則。
    
    - **pool_id**: 股票池 ID（必填）
    - **user_id**: 使用者 ID（必填）
    - **name**: 股票池名稱（必填）
    - **symbols**: 股票代碼列表（必填）
    """
    try:
        logger.api_info("POST", "/stock-pools/user/update-jobs")
        
        # 呼叫 Use Case
        result = use_case.execute(input_dto)
        
        # 使用 API 回應包裝器
        return api_response_with_logging(result.model_dump(), request)
        
    except Exception as e:
        logger.api_error("UpdateUserStockPoolError", str(e))
        return api_response_with_logging(e, request)


@router.post(
    "/user/delete-jobs",
    summary="刪除使用者股票池",
    description="刪除指定使用者的股票池",
    response_description="刪除成功後返回成功狀態",
    responses=combine_responses(
        success_response(
            {
                "success": True
            },
            "刪除成功"
        ),
        error_response(404, "StockPoolNotFoundError", "Stock pool not found", "股票池不存在"),
        error_response(422, "StockPoolValidationError", "Invalid stock pool data", "股票池資料不合法"),
        error_response(422, "StockPoolOperationError", "Stock pool operation failed", "股票池操作失敗"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
    )
)
async def delete_user_stock_pool(
    request: Request,
    input_dto: DeleteUserStockPoolInputDTO,
    use_case: DeleteUserStockPoolUseCase = Depends(get_delete_user_stock_pool_use_case)
):
    """
    刪除使用者股票池
    
    刪除指定使用者的股票池。刪除後該股票池將無法再使用。
    
    刪除時需要提供：
    - **pool_id**: 股票池 ID（必填，例如 "user-pool-001"）
    - **user_id**: 使用者 ID（必填，例如 "user-001"）
    
    系統會驗證股票池是否存在且屬於該使用者，確保只有股票池的擁有者才能刪除。
    
    - **pool_id**: 股票池 ID（必填）
    - **user_id**: 使用者 ID（必填）
    """
    try:
        logger.api_info("POST", "/stock-pools/user/delete-jobs")
        
        # 呼叫 Use Case
        result = use_case.execute(input_dto)
        
        # 使用 API 回應包裝器
        return api_response_with_logging(result.model_dump(), request)
        
    except Exception as e:
        logger.api_error("DeleteUserStockPoolError", str(e))
        return api_response_with_logging(e, request)


@router.get(
    "/snapshots",
    summary="取得股票池快照",
    description="取得指定股票池的快照資訊，支援預設股票池和使用者股票池",
    response_description="取得成功後返回股票池快照資料",
    responses=combine_responses(
        success_response(
            {
                "snapshot": {
                    "pool_id": "default-pool-001",
                    "name": "上市股票池",
                    "symbols": ["AAPL", "MSFT", "GOOGL"],
                    "fetched_at": "2024-01-15T10:30:00"
                }
            },
            "取得成功"
        ),
        error_response(404, "StockPoolNotFoundError", "Stock pool not found", "股票池不存在"),
        error_response(422, "StockPoolValidationError", "Invalid stock pool type or missing user_id", "股票池類型不合法或缺少使用者 ID"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
    )
)
async def provide_stock_pool_snapshot(
    request: Request,
    pool_id: str = Query(..., description="股票池 ID", example="default-pool-001"),
    type: str = Query(..., description="股票池類型（'default' 或 'user'）", example="default"),
    user_id: Optional[str] = Query(None, description="使用者 ID（當 type 為 'user' 時需要）", example="user-001"),
    use_case: ProvideStockPoolSnapshotUseCase = Depends(get_provide_stock_pool_snapshot_use_case)
):
    """
    取得股票池快照
    
    取得指定股票池的快照資訊。快照包含股票池的基本資訊和建立時間，用於確保跨模組的一致性。
    
    支援兩種股票池類型：
    - **default**: 預設股票池（系統預先定義的股票池）
    - **user**: 使用者股票池（使用者自訂的股票池）
    
    查詢參數：
    - **pool_id**: 股票池 ID（必填，例如 "default-pool-001"）
    - **type**: 股票池類型（必填，'default' 或 'user'）
    - **user_id**: 使用者 ID（當 type 為 'user' 時必填，例如 "user-001"）
    
    快照資訊包括：
    - **pool_id**: 股票池 ID
    - **name**: 股票池名稱
    - **symbols**: 股票代碼列表
    - **fetched_at**: 快照建立時間
    
    - **pool_id**: 股票池 ID（必填，查詢參數）
    - **type**: 股票池類型（必填，查詢參數）
    - **user_id**: 使用者 ID（選填，查詢參數，當 type 為 'user' 時必填）
    """
    try:
        logger.api_info("GET", "/stock-pools/snapshots")
        
        # 建立輸入 DTO
        input_dto = ProvideStockPoolSnapshotInputDTO(
            pool_id=pool_id,
            type=type,
            user_id=user_id
        )
        
        # 呼叫 Use Case
        result = use_case.execute(input_dto)
        
        # 使用 API 回應包裝器
        return api_response_with_logging(result.model_dump(), request)
        
    except Exception as e:
        logger.api_error("ProvideStockPoolSnapshotError", str(e))
        return api_response_with_logging(e, request)


