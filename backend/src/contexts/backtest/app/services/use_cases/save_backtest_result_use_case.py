"""
save_backtest_result_use_case.py - 儲存回測結果 Use Case
實作儲存回測結果的業務邏輯
"""

from src.contexts.backtest.app.dtos.save_backtest_result_dto import (
    SaveBacktestResultInputDTO,
    SaveBacktestResultOutputDTO
)
from src.contexts.backtest.app.errors import BacktestValidationError, BacktestOperationError
from src.contexts.backtest.domain.repositories.backtest_result_repository import BacktestResultRepository
from src.contexts.backtest.domain.entities.backtest_result import BacktestResult
from src.contexts.backtest.domain.errors.backtest_errors import BacktestResultError
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class SaveBacktestResultUseCase:
    """
    儲存回測結果 Use Case
    
    流程：
    1. 整合 winRate、maxDrawdown、totalReturn
    2. 寫入 BacktestResult
    
    錯誤：
    - BacktestValidationError: 回測結果資料驗證失敗
    - BacktestOperationError: 儲存回測結果操作失敗
    """
    
    def __init__(self, backtest_result_repository: BacktestResultRepository):
        """
        初始化 SaveBacktestResultUseCase
        
        Args:
            backtest_result_repository: 回測結果儲存庫
        """
        self.backtest_result_repository = backtest_result_repository
    
    @handle_app_errors
    def execute(self, input_dto: SaveBacktestResultInputDTO) -> SaveBacktestResultOutputDTO:
        """
        執行儲存回測結果流程
        
        Args:
            input_dto: 儲存回測結果輸入 DTO
            
        Returns:
            SaveBacktestResultOutputDTO: 儲存回測結果輸出 DTO
            
        Raises:
            BacktestValidationError: 回測結果資料驗證失敗
            BacktestOperationError: 儲存回測結果操作失敗
        """
        logger.info(f"SaveBacktestResultUseCase.execute - 開始儲存回測結果 backtest_id={input_dto.backtest_id}")
        
        try:
            # 驗證輸入資料（DTO的Pydantic驗證已經處理了ID必須是正整數）
            
            if not (0.0 <= input_dto.win_rate <= 1.0):
                raise BacktestValidationError("勝率必須在 0.0 到 1.0 之間")
            
            if input_dto.max_drawdown < 0:
                raise BacktestValidationError("最大回撤必須大於或等於 0")
            
            # 整合 winRate、maxDrawdown、totalReturn，建立 BacktestResult Entity
            try:
                backtest_result = BacktestResult.create(
                    backtest_id=input_dto.backtest_id,
                    win_rate=input_dto.win_rate,
                    max_drawdown=input_dto.max_drawdown,
                    total_return=input_dto.total_return,
                    annualized_return=input_dto.annualized_return,
                    max_single_gain=input_dto.max_single_gain,
                    max_single_loss=input_dto.max_single_loss,
                )
                logger.info(f"SaveBacktestResultUseCase.execute - 已建立 BacktestResult entity backtest_id={backtest_result.backtest_id}")
            except BacktestResultError as e:
                logger.error(f"SaveBacktestResultUseCase.execute - Domain 層驗證錯誤: {str(e)}")
                raise BacktestValidationError(f"回測結果資料驗證失敗: {str(e)}")
            
            # 寫入 BacktestResultRepository
            try:
                saved_result = self.backtest_result_repository.save(backtest_result)
                logger.info(f"SaveBacktestResultUseCase.execute - 成功儲存回測結果 backtest_id={saved_result.backtest_id}")
            except Exception as e:
                logger.error(f"SaveBacktestResultUseCase.execute - 儲存失敗: {str(e)}")
                raise BacktestOperationError(f"儲存回測結果失敗: {str(e)}")
            
            return SaveBacktestResultOutputDTO(success=True)
            
        except (BacktestValidationError, BacktestOperationError):
            # 重新拋出應用層錯誤
            raise
        except Exception as e:
            logger.error(f"SaveBacktestResultUseCase.execute - 未預期的錯誤: {str(e)}")
            raise BacktestOperationError(f"儲存回測結果失敗: {str(e)}")

