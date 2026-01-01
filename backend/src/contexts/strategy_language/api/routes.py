"""
routes.py - StrategyLanguage API Routes
提供 StrategyLanguage Context 的 API 端點
"""

from fastapi import APIRouter, Request, Depends, HTTPException
from typing import List

from src.contexts.strategy_language.app import (
    CreateConditionInputDTO,
    UpdateConditionInputDTO,
    CreateConditionGroupInputDTO,
    UpdateConditionGroupInputDTO,
    EvaluateStrategyInputDTO,
    GetRequiredIndicatorsInputDTO,
    CreateStrategyInputDTO,
    UpdateStrategyInputDTO,
    CreateStrategyGroupInputDTO,
    UpdateStrategyGroupInputDTO,
    AddStrategyToGroupInputDTO,
    RemoveStrategyFromGroupInputDTO,
)
from src.contexts.strategy_language.app.services.use_cases.manage_condition_use_case import ManageConditionUseCase
from src.contexts.strategy_language.app.services.use_cases.manage_condition_group_use_case import ManageConditionGroupUseCase
from src.contexts.strategy_language.app.services.use_cases.manage_strategy_v2_use_case import ManageStrategyV2UseCase
from src.contexts.strategy_language.app.services.use_cases.manage_strategy_group_use_case import ManageStrategyGroupUseCase
from src.contexts.strategy_language.app.services.use_cases.manage_strategy_group_member_use_case import ManageStrategyGroupMemberUseCase
from src.contexts.strategy_language.app.services.use_cases.get_required_indicators_use_case import GetRequiredIndicatorsUseCase
from src.contexts.strategy_language.app.services.use_cases.evaluate_strategy_v2_use_case import EvaluateStrategyV2UseCase

# Infra 層 Repository 實作
from src.contexts.strategy_language.infra.repositories.strategy_repository_impl import SqlStrategyRepository
from src.contexts.strategy_language.infra.repositories.strategy_group_repository_impl import SqlStrategyGroupRepository
from src.contexts.strategy_language.infra.repositories.strategy_group_member_repository_impl import SqlStrategyGroupMemberRepository
from src.contexts.strategy_language.infra.repositories.condition_repository_v2_impl import SqlConditionRepositoryV2
from src.contexts.strategy_language.infra.repositories.condition_group_repository_impl import SqlConditionGroupRepository
from src.contexts.strategy_language.infra.adapters.indicator_engine_adapter import IndicatorEngineAdapter
from src.contexts.strategy_language.infra.adapters.market_data_adapter import MarketDataAdapter

# Shared API 工具
from src.shared.api.api_wrapper import api_response_with_logging
from src.shared.api.responses import (
    success_response,
    error_response,
    combine_responses,
)
from src.core.logger.logger import logger


# 創建路由器
router = APIRouter(
    prefix="/strategy-language",
    tags=["策略語言管理"],
    responses=error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
)


# 依賴注入函數
def get_strategy_repository() -> SqlStrategyRepository:
    """取得 Strategy Repository 依賴"""
    return SqlStrategyRepository()


def get_strategy_group_repository() -> SqlStrategyGroupRepository:
    """取得 StrategyGroup Repository 依賴"""
    return SqlStrategyGroupRepository()


def get_condition_repository_v2() -> SqlConditionRepositoryV2:
    return SqlConditionRepositoryV2()


def get_condition_group_repository() -> SqlConditionGroupRepository:
    return SqlConditionGroupRepository()

def get_strategy_group_member_repository() -> SqlStrategyGroupMemberRepository:
    return SqlStrategyGroupMemberRepository()


def get_indicator_engine_service() -> IndicatorEngineAdapter:
    """取得 IndicatorEngine Service 依賴"""
    return IndicatorEngineAdapter()


def get_market_data_service() -> MarketDataAdapter:
    """取得 MarketData Service 依賴"""
    return MarketDataAdapter()


# V2 UseCase DI
def get_manage_condition_use_case(
    repo: SqlConditionRepositoryV2 = Depends(get_condition_repository_v2),
) -> ManageConditionUseCase:
    return ManageConditionUseCase(condition_repository=repo)


def get_manage_condition_group_use_case(
    repo: SqlConditionGroupRepository = Depends(get_condition_group_repository),
) -> ManageConditionGroupUseCase:
    return ManageConditionGroupUseCase(group_repository=repo)


def get_manage_strategy_v2_use_case(
    strategy_repository: SqlStrategyRepository = Depends(get_strategy_repository),
) -> ManageStrategyV2UseCase:
    return ManageStrategyV2UseCase(strategy_repository=strategy_repository)

def get_manage_strategy_group_use_case(
    group_repository: SqlStrategyGroupRepository = Depends(get_strategy_group_repository),
) -> ManageStrategyGroupUseCase:
    return ManageStrategyGroupUseCase(group_repository=group_repository)

def get_manage_strategy_group_member_use_case(
    member_repository: SqlStrategyGroupMemberRepository = Depends(get_strategy_group_member_repository),
    group_repository: SqlStrategyGroupRepository = Depends(get_strategy_group_repository),
    strategy_repository: SqlStrategyRepository = Depends(get_strategy_repository),
) -> ManageStrategyGroupMemberUseCase:
    return ManageStrategyGroupMemberUseCase(
        member_repository=member_repository,
        group_repository=group_repository,
        strategy_repository=strategy_repository,
    )

def get_required_indicators_use_case(
    strategy_repository: SqlStrategyRepository = Depends(get_strategy_repository),
    condition_group_repository: SqlConditionGroupRepository = Depends(get_condition_group_repository),
    condition_repository: SqlConditionRepositoryV2 = Depends(get_condition_repository_v2),
) -> GetRequiredIndicatorsUseCase:
    return GetRequiredIndicatorsUseCase(
        strategy_repository=strategy_repository,
        condition_group_repository=condition_group_repository,
        condition_repository=condition_repository,
    )


def get_evaluate_strategy_v2_use_case(
    strategy_repository: SqlStrategyRepository = Depends(get_strategy_repository),
    condition_group_repository: SqlConditionGroupRepository = Depends(get_condition_group_repository),
    condition_repository: SqlConditionRepositoryV2 = Depends(get_condition_repository_v2),
) -> EvaluateStrategyV2UseCase:
    return EvaluateStrategyV2UseCase(
        strategy_repository=strategy_repository,
        condition_group_repository=condition_group_repository,
        condition_repository=condition_repository,
    )


@router.post(
    "/conditions",
    summary="新增條件（新模型）",
    description="條件表達式允許 bar.open/high/low/close/volume、ind.*、trade.last_trade_price（兼容 lastTradePrice）、trade.position_size，僅數值運算符 + - * / ** %",
    responses=combine_responses(
        success_response({"id": 1}, "建立成功"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤"),
    ),
)
async def create_condition_v2(
    request: Request,
    input_dto: CreateConditionInputDTO,
    use_case: ManageConditionUseCase = Depends(get_manage_condition_use_case),
):
    result = use_case.create(input_dto)
    return api_response_with_logging(result.model_dump(), request)


@router.put(
    "/conditions",
    summary="更新條件（新模型）",
    description="條件表達式允許 bar.open/high/low/close/volume、ind.*、trade.last_trade_price（兼容 lastTradePrice）、trade.position_size，僅數值運算符 + - * / ** %",
    responses=combine_responses(
        success_response({"id": 1}, "更新成功"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤"),
    ),
)
async def update_condition_v2(
    request: Request,
    input_dto: UpdateConditionInputDTO,
    use_case: ManageConditionUseCase = Depends(get_manage_condition_use_case),
):
    result = use_case.update(input_dto)
    return api_response_with_logging(result.model_dump(), request)


@router.get(
    "/conditions",
    summary="列出條件（新模型）",
    responses=combine_responses(
        success_response({"items": []}, "查詢成功"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤"),
    ),
)
async def list_conditions_v2(
    request: Request,
    use_case: ManageConditionUseCase = Depends(get_manage_condition_use_case),
):
    result = use_case.list_all()
    return api_response_with_logging(result.model_dump(), request)


@router.delete(
    "/conditions/{condition_id}",
    summary="刪除條件（軟刪除，新模型）",
    responses=combine_responses(
        success_response({"success": True}, "刪除成功"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤"),
    ),
)
async def delete_condition_v2(
    request: Request,
    condition_id: int,
    use_case: ManageConditionUseCase = Depends(get_manage_condition_use_case),
):
    result = use_case.delete(condition_id)
    return api_response_with_logging(result.model_dump(), request)


@router.post(
    "/condition-groups",
    summary="新增條件組（新模型）",
    description="條件邏輯僅允許數字、&、|、!、括號，需括號平衡且至少一個條件 ID",
    responses=combine_responses(
        success_response({"id": 1}, "建立成功"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤"),
    ),
)
async def create_condition_group_v2(
    request: Request,
    input_dto: CreateConditionGroupInputDTO,
    use_case: ManageConditionGroupUseCase = Depends(get_manage_condition_group_use_case),
):
    result = use_case.create(input_dto)
    return api_response_with_logging(result.model_dump(), request)


@router.put(
    "/condition-groups",
    summary="更新條件組（新模型）",
    description="條件邏輯僅允許數字、&、|、!、括號，需括號平衡且至少一個條件 ID",
    responses=combine_responses(
        success_response({"id": 1}, "更新成功"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤"),
    ),
)
async def update_condition_group_v2(
    request: Request,
    input_dto: UpdateConditionGroupInputDTO,
    use_case: ManageConditionGroupUseCase = Depends(get_manage_condition_group_use_case),
):
    result = use_case.update(input_dto)
    return api_response_with_logging(result.model_dump(), request)


@router.get(
    "/condition-groups",
    summary="列出條件組（新模型）",
    responses=combine_responses(
        success_response({"items": []}, "查詢成功"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤"),
    ),
)
async def list_condition_groups_v2(
    request: Request,
    use_case: ManageConditionGroupUseCase = Depends(get_manage_condition_group_use_case),
):
    result = use_case.list_all()
    return api_response_with_logging(result.model_dump(), request)


@router.delete(
    "/condition-groups/{group_id}",
    summary="刪除條件組（軟刪除，新模型）",
    responses=combine_responses(
        success_response({"success": True}, "刪除成功"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤"),
    ),
)
async def delete_condition_group_v2(
    request: Request,
    group_id: int,
    use_case: ManageConditionGroupUseCase = Depends(get_manage_condition_group_use_case),
):
    result = use_case.delete(group_id)
    return api_response_with_logging(result.model_dump(), request)


# Strategy Groups (分類)
@router.post(
    "/strategy-groups",
    summary="新增策略群組",
    responses=combine_responses(
        success_response({"id": 1}, "建立成功"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤"),
    ),
)
async def create_strategy_group(
    request: Request,
    input_dto: CreateStrategyGroupInputDTO,
    use_case: ManageStrategyGroupUseCase = Depends(get_manage_strategy_group_use_case),
):
    result = use_case.create(input_dto)
    return api_response_with_logging(result.model_dump(), request)


@router.put(
    "/strategy-groups",
    summary="更新策略群組",
    responses=combine_responses(
        success_response({"id": 1}, "更新成功"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤"),
    ),
)
async def update_strategy_group(
    request: Request,
    input_dto: UpdateStrategyGroupInputDTO,
    use_case: ManageStrategyGroupUseCase = Depends(get_manage_strategy_group_use_case),
):
    result = use_case.update(input_dto)
    return api_response_with_logging(result.model_dump(), request)


@router.get(
    "/strategy-groups",
    summary="列出策略群組",
    responses=combine_responses(
        success_response({"items": []}, "查詢成功"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤"),
    ),
)
async def list_strategy_groups(
    request: Request,
    use_case: ManageStrategyGroupUseCase = Depends(get_manage_strategy_group_use_case),
):
    result = use_case.list_all()
    return api_response_with_logging(result.model_dump(), request)


@router.delete(
    "/strategy-groups/{group_id}",
    summary="刪除策略群組",
    responses=combine_responses(
        success_response({"success": True}, "刪除成功"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤"),
    ),
)
async def delete_strategy_group(
    request: Request,
    group_id: int,
    use_case: ManageStrategyGroupUseCase = Depends(get_manage_strategy_group_use_case),
):
    result = use_case.delete(group_id)
    return api_response_with_logging(result.model_dump(), request)


# Strategy Group Members (群組-策略對應)
@router.post(
    "/strategy-group-members",
    summary="將策略加入群組",
    responses=combine_responses(
        success_response({"group_id": 1, "strategy_id": 1}, "加入成功"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤"),
    ),
)
async def add_strategy_group_member(
    request: Request,
    input_dto: AddStrategyToGroupInputDTO,
    use_case: ManageStrategyGroupMemberUseCase = Depends(get_manage_strategy_group_member_use_case),
):
    result = use_case.add(input_dto)
    return api_response_with_logging(result.model_dump(), request)


@router.delete(
    "/strategy-group-members",
    summary="將策略自群組移除",
    responses=combine_responses(
        success_response({"group_id": 1, "strategy_id": 1}, "移除成功"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤"),
    ),
)
async def remove_strategy_group_member(
    request: Request,
    input_dto: RemoveStrategyFromGroupInputDTO,
    use_case: ManageStrategyGroupMemberUseCase = Depends(get_manage_strategy_group_member_use_case),
):
    result = use_case.remove(input_dto)
    return api_response_with_logging(result.model_dump(), request)


@router.get(
    "/strategy-group-members/by-group/{group_id}",
    summary="列出群組內策略",
    responses=combine_responses(
        success_response({"items": []}, "查詢成功"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤"),
    ),
)
async def list_members_by_group(
    request: Request,
    group_id: int,
    use_case: ManageStrategyGroupMemberUseCase = Depends(get_manage_strategy_group_member_use_case),
):
    result = use_case.list_by_group(group_id)
    return api_response_with_logging(result.model_dump(), request)


@router.get(
    "/strategy-group-members/by-strategy/{strategy_id}",
    summary="列出策略所屬群組",
    responses=combine_responses(
        success_response({"items": []}, "查詢成功"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤"),
    ),
)
async def list_groups_by_strategy(
    request: Request,
    strategy_id: int,
    use_case: ManageStrategyGroupMemberUseCase = Depends(get_manage_strategy_group_member_use_case),
):
    result = use_case.list_by_strategy(strategy_id)
    return api_response_with_logging(result.model_dump(), request)


@router.post(
    "/strategies",
    summary="新增策略（新模型）",
    responses=combine_responses(
        success_response({"id": 1}, "建立成功"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤"),
    ),
)
async def create_strategy_v2(
    request: Request,
    input_dto: CreateStrategyInputDTO,
    use_case: ManageStrategyV2UseCase = Depends(get_manage_strategy_v2_use_case),
):
    result = use_case.create(input_dto)
    return api_response_with_logging(result.model_dump(), request)


@router.put(
    "/strategies",
    summary="更新策略（新模型）",
    responses=combine_responses(
        success_response({"id": 1}, "更新成功"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤"),
    ),
)
async def update_strategy_v2(
    request: Request,
    input_dto: UpdateStrategyInputDTO,
    use_case: ManageStrategyV2UseCase = Depends(get_manage_strategy_v2_use_case),
):
    result = use_case.update(input_dto)
    return api_response_with_logging(result.model_dump(), request)


@router.get(
    "/strategies",
    summary="列出策略（新模型）",
    responses=combine_responses(
        success_response({"items": []}, "查詢成功"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤"),
    ),
)
async def list_strategies_v2(
    request: Request,
    use_case: ManageStrategyV2UseCase = Depends(get_manage_strategy_v2_use_case),
):
    result = use_case.list_all()
    return api_response_with_logging(result.model_dump(), request)


@router.delete(
    "/strategies/{strategy_id}",
    summary="刪除策略（軟刪除，新模型）",
    responses=combine_responses(
        success_response({"success": True}, "刪除成功"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤"),
    ),
)
async def delete_strategy_v2(
    request: Request,
    strategy_id: int,
    use_case: ManageStrategyV2UseCase = Depends(get_manage_strategy_v2_use_case),
):
    result = use_case.delete(strategy_id)
    return api_response_with_logging(result.model_dump(), request)


@router.post(
    "/strategies/required-indicators",
    summary="取得策略所需指標",
    responses=combine_responses(
        success_response({"indicators": []}, "查詢成功"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤"),
    ),
)
async def get_required_indicators(
    request: Request,
    input_dto: GetRequiredIndicatorsInputDTO,
    use_case: GetRequiredIndicatorsUseCase = Depends(get_required_indicators_use_case),
):
    result = use_case.execute(input_dto)
    return api_response_with_logging(result.model_dump(), request)


@router.post(
    "/strategies/evaluate",
    summary="評估策略（BUY/SELL/PASS）",
    responses=combine_responses(
        success_response({"decision": "PASS", "matched_condition_ids": []}, "評估成功"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤"),
    ),
)
async def evaluate_strategy_v2(
    request: Request,
    input_dto: EvaluateStrategyInputDTO,
    use_case: EvaluateStrategyV2UseCase = Depends(get_evaluate_strategy_v2_use_case),
):
    result = use_case.execute(input_dto)
    return api_response_with_logging(result.model_dump(), request)
