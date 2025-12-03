"""
get_backtest_history_record_use_case.py - 取得回測歷史紀錄 Use Case
實作取得回測歷史紀錄的業務邏輯
"""

from src.contexts.backtest.app.dtos.get_backtest_history_record_dto import (
    GetBacktestHistoryRecordInputDTO,
    GetBacktestHistoryRecordOutputDTO
)
from src.contexts.backtest.app.errors import BacktestValidationError, BacktestNotFoundError, BacktestOperationError
from src.contexts.backtest.domain.repositories.backtest_history_repository import BacktestHistoryRepository
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class GetBacktestHistoryRecordUseCase:
    """
    取得回測歷史紀錄 Use Case
    
    流程：
    1. 讀取 BacktestHistoryRepository
    2. 回傳 BacktestHistory
    
    錯誤：
    - BacktestValidationError: 查詢參數驗證失敗
    - BacktestNotFoundError: 回測歷史紀錄不存在
    - BacktestOperationError: 取得回測歷史紀錄操作失敗
    """
    
    def __init__(self, backtest_history_repository: BacktestHistoryRepository):
        """
        初始化 GetBacktestHistoryRecordUseCase
        
        Args:
            backtest_history_repository: 回測歷史紀錄儲存庫
        """
        self.backtest_history_repository = backtest_history_repository
    
    @handle_app_errors
    def execute(self, input_dto: GetBacktestHistoryRecordInputDTO) -> GetBacktestHistoryRecordOutputDTO:
        """
        執行取得回測歷史紀錄流程
        
        Args:
            input_dto: 取得回測歷史紀錄輸入 DTO
            
        Returns:
            GetBacktestHistoryRecordOutputDTO: 取得回測歷史紀錄輸出 DTO
            
        Raises:
            BacktestValidationError: 查詢參數驗證失敗
            BacktestNotFoundError: 回測歷史紀錄不存在
            BacktestOperationError: 取得回測歷史紀錄操作失敗
        """
        logger.info(f"GetBacktestHistoryRecordUseCase.execute - 開始取得回測歷史紀錄 backtest_record_id={input_dto.backtest_record_id}")
        
        try:
            # 驗證輸入資料
            if not input_dto.backtest_record_id or not input_dto.backtest_record_id.strip():
                raise BacktestValidationError("回測紀錄 ID 不可為空")
            
            # 讀取 BacktestHistoryRepository
            try:
                backtest_history = self.backtest_history_repository.find_by_id(input_dto.backtest_record_id)
                
                if backtest_history is None:
                    logger.warn(f"GetBacktestHistoryRecordUseCase.execute - 回測歷史紀錄不存在 backtest_record_id={input_dto.backtest_record_id}")
                    raise BacktestNotFoundError(f"回測歷史紀錄不存在: {input_dto.backtest_record_id}")
                
                logger.info(f"GetBacktestHistoryRecordUseCase.execute - 成功取得回測歷史紀錄 backtest_record_id={backtest_history.backtest_record_id}")
            except BacktestNotFoundError:
                raise
            except Exception as e:
                logger.error(f"GetBacktestHistoryRecordUseCase.execute - 查詢失敗: {str(e)}")
                raise BacktestOperationError(f"取得回測歷史紀錄失敗: {str(e)}")
            
            # 回傳 BacktestHistory
            return GetBacktestHistoryRecordOutputDTO(history=backtest_history)
            
        except (BacktestValidationError, BacktestNotFoundError, BacktestOperationError):
            # 重新拋出應用層錯誤
            raise
        except Exception as e:
            logger.error(f"GetBacktestHistoryRecordUseCase.execute - 未預期的錯誤: {str(e)}")
            raise BacktestOperationError(f"取得回測歷史紀錄失敗: {str(e)}")

