"""
query_backtest_results_use_case.py - 篩選回測結果 Use Case
"""

from src.contexts.backtest.app.dtos.query_backtest_results_dto import (
    QueryBacktestResultsInputDTO,
    QueryBacktestResultsOutputDTO,
    BacktestResultItemDTO,
)
from src.contexts.backtest.domain.repositories.backtest_result_repository import BacktestResultRepository
from src.shared.decorators import handle_app_errors
from src.core.logger.logger import logger


class QueryBacktestResultsUseCase:
    """
    依多條件篩選回測結果
    """

    def __init__(self, backtest_result_repository: BacktestResultRepository):
        self.backtest_result_repository = backtest_result_repository

    @handle_app_errors
    def execute(self, input_dto: QueryBacktestResultsInputDTO) -> QueryBacktestResultsOutputDTO:
        logger.info("QueryBacktestResultsUseCase.execute - 開始篩選回測結果")

        results = self.backtest_result_repository.find_by_filters(
            min_win_rate=input_dto.min_win_rate,
            max_max_drawdown=input_dto.max_max_drawdown,
            min_total_return=input_dto.min_total_return,
            min_annualized_return=input_dto.min_annualized_return,
            min_max_single_gain=input_dto.min_max_single_gain,
            max_max_single_loss=input_dto.max_max_single_loss,
        )

        dto_list = [
            BacktestResultItemDTO(
                backtest_id=r.backtest_id,
                win_rate=r.win_rate,
                max_drawdown=r.max_drawdown,
                total_return=r.total_return,
                annualized_return=r.annualized_return,
                max_single_gain=r.max_single_gain,
                max_single_loss=r.max_single_loss,
            )
            for r in results
        ]

        return QueryBacktestResultsOutputDTO(results=dto_list)


