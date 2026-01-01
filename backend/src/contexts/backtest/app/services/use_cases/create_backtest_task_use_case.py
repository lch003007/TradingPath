"""
create_backtest_task_use_case.py - 創建回測任務 Use Case
實作創建回測任務的業務邏輯
"""

from src.contexts.backtest.app.dtos.create_backtest_task_dto import (
    CreateBacktestTaskInputDTO,
    CreateBacktestTaskOutputDTO,
    BacktestTaskDTO
)
from src.contexts.backtest.app.errors import BacktestValidationError, BacktestOperationError
from src.contexts.backtest.domain.repositories.backtest_repository import BacktestRepository
from src.contexts.backtest.domain.entities.backtest_task import BacktestTask
from src.contexts.backtest.domain.errors.backtest_errors import BacktestTaskError
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class CreateBacktestTaskUseCase:
    """
    創建回測任務 Use Case
    
    流程：
    1. 驗證輸入資料
    2. 使用 BacktestTask.create() 建立實體
    3. 儲存到 BacktestRepository
    4. 返回創建的回測任務資訊
    
    錯誤：
    - BacktestValidationError: 回測任務資料驗證失敗
    - BacktestOperationError: 創建回測任務操作失敗
    """
    
    def __init__(self, backtest_repository: BacktestRepository):
        """
        初始化 CreateBacktestTaskUseCase
        
        Args:
            backtest_repository: 回測任務儲存庫
        """
        self.backtest_repository = backtest_repository
    
    @handle_app_errors
    def execute(self, input_dto: CreateBacktestTaskInputDTO) -> CreateBacktestTaskOutputDTO:
        """
        執行創建回測任務流程
        
        Args:
            input_dto: 創建回測任務輸入 DTO
            
        Returns:
            CreateBacktestTaskOutputDTO: 創建回測任務輸出 DTO
            
        Raises:
            BacktestValidationError: 回測任務資料驗證失敗
            BacktestOperationError: 創建回測任務操作失敗
        """
        logger.info(f"CreateBacktestTaskUseCase.execute - 開始創建回測任務 strategy_id={input_dto.strategy_id} user_capital_pool_id={input_dto.user_capital_pool_id}")
        
        try:
            # 驗證輸入資料（DTO的Pydantic驗證已經處理了ID必須是正整數，這裡只驗證日期）
            if input_dto.start_date > input_dto.end_date:
                raise BacktestValidationError(f"開始日期 ({input_dto.start_date}) 必須小於或等於結束日期 ({input_dto.end_date})")
            
            # 建立 BacktestTask Entity
            try:
                backtest_task = BacktestTask.create(
                    strategy_id=input_dto.strategy_id,
                    user_capital_pool_id=input_dto.user_capital_pool_id,
                    start_date=input_dto.start_date,
                    end_date=input_dto.end_date,
                    backtest_id=input_dto.backtest_id
                )
                logger.info(f"CreateBacktestTaskUseCase.execute - 已建立 BacktestTask entity backtest_id={backtest_task.backtest_id}")
            except BacktestTaskError as e:
                logger.error(f"CreateBacktestTaskUseCase.execute - Domain 層驗證錯誤: {str(e)}")
                raise BacktestValidationError(f"回測任務資料驗證失敗: {str(e)}")
            
            # 儲存到 BacktestRepository
            try:
                saved_task = self.backtest_repository.save(backtest_task)
                logger.info(f"CreateBacktestTaskUseCase.execute - 成功儲存回測任務 backtest_id={saved_task.backtest_id}")
            except Exception as e:
                logger.error(f"CreateBacktestTaskUseCase.execute - 儲存回測任務失敗: {str(e)}")
                raise BacktestOperationError(f"儲存回測任務失敗: {str(e)}")
            
            # 建立輸出 DTO
            backtest_task_dto = BacktestTaskDTO(
                backtest_id=saved_task.backtest_id,
                strategy_id=saved_task.strategy_id,
                user_capital_pool_id=saved_task.user_capital_pool_id,
                start_date=saved_task.start_date,
                end_date=saved_task.end_date
            )
            
            return CreateBacktestTaskOutputDTO(backtest_task=backtest_task_dto)
            
        except BacktestValidationError:
            raise
        except BacktestOperationError:
            raise
        except Exception as e:
            logger.error(f"CreateBacktestTaskUseCase.execute - 未預期的錯誤: {str(e)}")
            raise BacktestOperationError(f"創建回測任務時發生未預期的錯誤: {str(e)}")

