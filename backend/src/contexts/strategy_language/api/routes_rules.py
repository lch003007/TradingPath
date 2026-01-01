"""
routes_rules.py - 策略規則 CRUD
"""

from fastapi import APIRouter, Depends, Request

from src.contexts.strategy_language.app.dtos.strategy_rule_dto import (
    CreateStrategyRuleInputDTO,
    UpdateStrategyRuleInputDTO,
    DeleteStrategyRuleInputDTO,
)
from src.contexts.strategy_language.app.services.use_cases.manage_strategy_rules_use_case import ManageStrategyRulesUseCase
from src.contexts.strategy_language.infra.repositories.strategy_rule_repository_impl import SqlStrategyRuleRepository
from src.contexts.strategy_language.infra.repositories.strategy_repository_impl import SqlStrategyRepository
from src.shared.api.api_wrapper import api_response_with_logging
from src.shared.api.responses import (
    success_response,
    error_response,
    combine_responses,
)
from src.shared.decorators.error_handler import handle_api_errors
from src.core.logger.logger import logger

router = APIRouter(
    prefix="/strategy-rules",
    tags=["策略規則"],
    responses=error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
)


def get_manage_rules_use_case() -> ManageStrategyRulesUseCase:
    return ManageStrategyRulesUseCase(
        rule_repository=SqlStrategyRuleRepository(),
        strategy_repository=SqlStrategyRepository(),
    )


@router.post(
    "",
    summary="新增策略規則",
    responses=combine_responses(
        success_response({"rule_id": 1}, "建立成功"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤"),
    ),
)
@handle_api_errors
async def create_rule(
    request: Request,
    input_dto: CreateStrategyRuleInputDTO,
    use_case: ManageStrategyRulesUseCase = Depends(get_manage_rules_use_case),
):
    logger.api_info("POST", "/strategy-rules")
    result = use_case.create(input_dto)
    return api_response_with_logging(result.model_dump(), request)


@router.put(
    "",
    summary="更新策略規則",
    responses=combine_responses(
        success_response({"rule_id": 1}, "更新成功"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤"),
    ),
)
@handle_api_errors
async def update_rule(
    request: Request,
    input_dto: UpdateStrategyRuleInputDTO,
    use_case: ManageStrategyRulesUseCase = Depends(get_manage_rules_use_case),
):
    logger.api_info("PUT", "/strategy-rules")
    result = use_case.update(input_dto)
    return api_response_with_logging(result.model_dump(), request)


@router.get(
    "/by-strategy/{strategy_id}",
    summary="列出策略規則",
    responses=combine_responses(
        success_response({"rules": []}, "查詢成功"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤"),
    ),
)
@handle_api_errors
async def list_rules(
    request: Request,
    strategy_id: int,
    use_case: ManageStrategyRulesUseCase = Depends(get_manage_rules_use_case),
):
    logger.api_info("GET", f"/strategy-rules/by-strategy/{strategy_id}")
    result = use_case.list_by_strategy(strategy_id)
    return api_response_with_logging(result.model_dump(), request)


@router.delete(
    "",
    summary="刪除策略規則",
    responses=combine_responses(
        success_response({"success": True}, "刪除成功"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤"),
    ),
)
@handle_api_errors
async def delete_rule(
    request: Request,
    input_dto: DeleteStrategyRuleInputDTO,
    use_case: ManageStrategyRulesUseCase = Depends(get_manage_rules_use_case),
):
    logger.api_info("DELETE", "/strategy-rules")
    result = use_case.delete(input_dto)
    return api_response_with_logging(result.model_dump(), request)

