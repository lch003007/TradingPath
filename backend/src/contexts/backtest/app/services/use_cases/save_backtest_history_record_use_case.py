"""
save_backtest_history_record_use_case.py - 儲存回測歷史紀錄 Use Case
實作儲存回測歷史紀錄的業務邏輯
"""

from src.contexts.backtest.app.dtos.save_backtest_history_record_dto import (
    SaveBacktestHistoryRecordInputDTO,
    SaveBacktestHistoryRecordOutputDTO
)
from src.contexts.backtest.app.errors import BacktestValidationError, BacktestOperationError
from src.contexts.backtest.domain.repositories.backtest_history_repository import BacktestHistoryRepository
from src.contexts.backtest.domain.entities.backtest_history import BacktestHistory
from src.contexts.backtest.domain.errors.backtest_errors import BacktestHistoryError
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class SaveBacktestHistoryRecordUseCase:
    """
    儲存回測歷史紀錄 Use Case
    
    流程：
    1. 建立 BacktestHistory
    2. 寫入 BacktestHistoryRepository
    
    錯誤：
    - BacktestValidationError: 回測歷史紀錄資料驗證失敗
    - BacktestOperationError: 儲存回測歷史紀錄操作失敗
    """
    
    def __init__(self, backtest_history_repository: BacktestHistoryRepository):
        """
        初始化 SaveBacktestHistoryRecordUseCase
        
        Args:
            backtest_history_repository: 回測歷史紀錄儲存庫
        """
        self.backtest_history_repository = backtest_history_repository
    
    @handle_app_errors
    def execute(self, input_dto: SaveBacktestHistoryRecordInputDTO) -> SaveBacktestHistoryRecordOutputDTO:
        """
        執行儲存回測歷史紀錄流程
        
        Args:
            input_dto: 儲存回測歷史紀錄輸入 DTO
            
        Returns:
            SaveBacktestHistoryRecordOutputDTO: 儲存回測歷史紀錄輸出 DTO
            
        Raises:
            BacktestValidationError: 回測歷史紀錄資料驗證失敗
            BacktestOperationError: 儲存回測歷史紀錄操作失敗
        """
        logger.info(f"SaveBacktestHistoryRecordUseCase.execute - 開始儲存回測歷史紀錄 user_id={input_dto.user_id} strategy_id={input_dto.strategy_id} backtest_id={input_dto.backtest_id}")
        
        try:
            # 驗證輸入資料
            if not input_dto.user_id or not input_dto.user_id.strip():
                raise BacktestValidationError("使用者 ID 不可為空")
            
            if not input_dto.strategy_id or not input_dto.strategy_id.strip():
                raise BacktestValidationError("策略 ID 不可為空")
            
            if not input_dto.backtest_id or not input_dto.backtest_id.strip():
                raise BacktestValidationError("回測任務 ID 不可為空")
            
            if not input_dto.summary or not isinstance(input_dto.summary, dict):
                raise BacktestValidationError("回測摘要必須是字典格式")
            
            # 建立 BacktestHistory Entity
            try:
                backtest_history = BacktestHistory.create(
                    user_id=input_dto.user_id,
                    strategy_id=input_dto.strategy_id,
                    backtest_id=input_dto.backtest_id,
                    summary=input_dto.summary
                )
                logger.info(f"SaveBacktestHistoryRecordUseCase.execute - 已建立 BacktestHistory entity backtest_record_id={backtest_history.backtest_record_id}")
            except BacktestHistoryError as e:
                logger.error(f"SaveBacktestHistoryRecordUseCase.execute - Domain 層驗證錯誤: {str(e)}")
                raise BacktestValidationError(f"回測歷史紀錄資料驗證失敗: {str(e)}")
            
            # 寫入 BacktestHistoryRepository
            try:
                saved_history = self.backtest_history_repository.save(backtest_history)
                logger.info(f"SaveBacktestHistoryRecordUseCase.execute - 成功儲存回測歷史紀錄 backtest_record_id={saved_history.backtest_record_id}")
            except Exception as e:
                logger.error(f"SaveBacktestHistoryRecordUseCase.execute - 儲存失敗: {str(e)}")
                raise BacktestOperationError(f"儲存回測歷史紀錄失敗: {str(e)}")
            
            return SaveBacktestHistoryRecordOutputDTO(
                backtest_record_id=saved_history.backtest_record_id,
                success=True
            )
            
        except (BacktestValidationError, BacktestOperationError):
            # 重新拋出應用層錯誤
            raise
        except Exception as e:
            logger.error(f"SaveBacktestHistoryRecordUseCase.execute - 未預期的錯誤: {str(e)}")
            raise BacktestOperationError(f"儲存回測歷史紀錄失敗: {str(e)}")

