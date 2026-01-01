"""
get_backtest_capital_config_use_case.py - 取得單一回測資金設定 Use Case
實作依 ID 取得單一回測初始資金的業務邏輯
"""

from src.contexts.backtest.app.dtos.get_backtest_capital_config_dto import (
    GetBacktestCapitalConfigOutputDTO
)
from src.contexts.backtest.app.errors import BacktestValidationError, BacktestOperationError
from src.contexts.backtest.domain.repositories.backtest_capital_config_repository import BacktestCapitalConfigRepository
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class GetBacktestCapitalConfigUseCase:
    """
    取得單一回測資金設定 Use Case
    
    流程：
    1. 驗證 config_id 和 user_id
    2. 根據 config_id 查詢回測資金設定
    3. 驗證該設定屬於當前使用者且未被刪除
    4. 轉換為輸出 DTO
    
    錯誤：
    - BacktestValidationError: 設定不存在或不屬於當前使用者
    - BacktestOperationError: 查詢操作失敗
    """
    
    def __init__(self, backtest_capital_config_repository: BacktestCapitalConfigRepository):
        """
        初始化 GetBacktestCapitalConfigUseCase
        
        Args:
            backtest_capital_config_repository: 回測資金設定儲存庫
        """
        self.backtest_capital_config_repository = backtest_capital_config_repository
    
    @handle_app_errors
    def execute(self, config_id: int, user_id: int) -> GetBacktestCapitalConfigOutputDTO:
        """
        執行取得單一回測資金設定流程
        
        Args:
            config_id: 設定 ID（整數）
            user_id: 使用者 ID（整數）
            
        Returns:
            GetBacktestCapitalConfigOutputDTO: 回測資金設定輸出 DTO
            
        Raises:
            BacktestValidationError: 設定不存在或不屬於當前使用者
            BacktestOperationError: 查詢操作失敗
        """
        logger.info(f"GetBacktestCapitalConfigUseCase.execute - 開始查詢回測資金設定 config_id={config_id} user_id={user_id}")
        
        try:
            # 驗證 config_id
            if not config_id or config_id <= 0:
                raise BacktestValidationError("Config ID must be a positive integer")
            
            # 驗證 user_id
            if not user_id or user_id <= 0:
                raise BacktestValidationError("User ID must be a positive integer")
            
            # 查詢回測資金設定（不包含已刪除的）
            config = self.backtest_capital_config_repository.find_by_id(config_id, include_deleted=False)
            
            # 驗證設定是否存在
            if not config:
                logger.warning(f"GetBacktestCapitalConfigUseCase.execute - 回測資金設定不存在 config_id={config_id}")
                raise BacktestValidationError(f"回測資金設定不存在 (config_id={config_id})")
            
            # 驗證該設定屬於當前使用者
            if config.user_id != user_id:
                logger.warning(f"GetBacktestCapitalConfigUseCase.execute - 回測資金設定不屬於當前使用者 config_id={config_id} config.user_id={config.user_id} user_id={user_id}")
                raise BacktestValidationError(f"回測資金設定不屬於當前使用者 (config_id={config_id})")
            
            # 轉換為輸出 DTO
            output_dto = GetBacktestCapitalConfigOutputDTO(
                id=config.id,
                name=config.name,
                initial_capital=config.initial_capital
            )
            
            logger.info(f"GetBacktestCapitalConfigUseCase.execute - 成功查詢回測資金設定 config_id={config_id} user_id={user_id}")
            
            return output_dto
            
        except BacktestValidationError:
            raise
        except Exception as e:
            logger.error(f"GetBacktestCapitalConfigUseCase.execute - 未預期的錯誤: {str(e)}")
            raise BacktestOperationError(f"查詢回測資金設定失敗: {str(e)}")

