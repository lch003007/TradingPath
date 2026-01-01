"""
routes_backtest_results.py - 回測結果查詢相關路由
"""

import asyncio
from fastapi import APIRouter, Request, Depends, Query

from src.contexts.backtest.app.dtos import (
    QueryBacktestResultsInputDTO,
)
from src.contexts.backtest.app.services.use_cases import (
    QueryBacktestResultsUseCase,
)
from src.contexts.backtest.infra.repositories.sql_backtest_result_repository import SqlBacktestResultRepository
from src.shared.api.api_wrapper import api_response_with_logging
from src.shared.api.responses import (
    success_response,
    error_response,
    combine_responses,
)
from src.shared.decorators.error_handler import handle_api_errors
from src.core.logger.logger import logger


router = APIRouter(
    prefix="",
    tags=["回測結果查詢"],
    responses=error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
)


def get_backtest_result_repository() -> SqlBacktestResultRepository:
    return SqlBacktestResultRepository()


def get_query_backtest_results_use_case(
    backtest_result_repository: SqlBacktestResultRepository = Depends(get_backtest_result_repository),
) -> QueryBacktestResultsUseCase:
    return QueryBacktestResultsUseCase(
        backtest_result_repository=backtest_result_repository
    )


@router.get(
    "/backtests/results/query",
    summary="篩選回測結果",
    description="依多條件（勝率/回撤/總報酬/年化/單筆盈虧）篩選回測結果",
    response_description="回測結果列表",
    responses=combine_responses(
        success_response(
            {
                "results": [
                    {
                        "backtest_id": 1,
                        "win_rate": 0.6,
                        "max_drawdown": 0.1,
                        "total_return": 0.2,
                        "annualized_return": 0.22,
                        "max_single_gain": 0.25,
                        "max_single_loss": -0.12,
                    }
                ]
            },
            "查詢成功"
        ),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
    )
)
@handle_api_errors
async def query_backtest_results(
    request: Request,
    min_win_rate: float | None = Query(None, description="最小勝率 0~1"),
    max_max_drawdown: float | None = Query(None, description="最大可接受回撤"),
    min_total_return: float | None = Query(None, description="最小總報酬率"),
    min_annualized_return: float | None = Query(None, description="最小年化報酬率"),
    min_max_single_gain: float | None = Query(None, description="單筆最大收益下限"),
    max_max_single_loss: float | None = Query(None, description="單筆最大虧損上限 (通常負數)"),
    use_case: QueryBacktestResultsUseCase = Depends(get_query_backtest_results_use_case),
):
    """
    依多條件篩選回測結果，條件皆為可選。
    """
    logger.api_info("GET", "/backtests/results/query")

    input_dto = QueryBacktestResultsInputDTO(
        min_win_rate=min_win_rate,
        max_max_drawdown=max_max_drawdown,
        min_total_return=min_total_return,
        min_annualized_return=min_annualized_return,
        min_max_single_gain=min_max_single_gain,
        max_max_single_loss=max_max_single_loss,
    )

    # 非重計算，直接同步即可；若未來耗時長可改用 asyncio.to_thread
    result = use_case.execute(input_dto)
    return api_response_with_logging(result.model_dump(), request)


