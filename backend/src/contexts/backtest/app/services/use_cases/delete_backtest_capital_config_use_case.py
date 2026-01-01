"""
delete_backtest_capital_config_use_case.py - 刪除回測資金設定 Use Case
實作刪除（軟刪除）回測資金設定的業務邏輯
"""

from src.contexts.backtest.app.dtos.delete_backtest_capital_config_dto import DeleteBacktestCapitalConfigOutputDTO
from src.contexts.backtest.domain.repositories.backtest_capital_config_repository import BacktestCapitalConfigRepository
from src.contexts.backtest.app.errors import BacktestNotFoundError, BacktestValidationError
from src.core.logger.logger import logger
from src.shared.decorators.error_handler import handle_app_errors


class DeleteBacktestCapitalConfigUseCase:
    """
    刪除回測資金設定 Use Case（軟刪除）
    
    流程：
    1. 查詢現有的資金設定
    2. 驗證使用者權限（設定屬於該使用者）
    3. 執行軟刪除（設定 deleted_at）
    4. 返回刪除結果
    
    錯誤：
    - BacktestNotFoundError: 資金設定不存在
    - BacktestValidationError: 權限不足
    """
    
    def __init__(self, backtest_capital_config_repository: BacktestCapitalConfigRepository):
        """
        初始化 DeleteBacktestCapitalConfigUseCase
        
        Args:
            backtest_capital_config_repository: 回測資金設定儲存庫
        """
        self.backtest_capital_config_repository = backtest_capital_config_repository
    
    @handle_app_errors
    def execute(self, config_id: int, user_id: int) -> DeleteBacktestCapitalConfigOutputDTO:
        """
        執行刪除（軟刪除）回測資金設定流程
        
        Args:
            config_id: 資金設定 ID
            user_id: 使用者 ID（從 JWT 取得）
            
        Returns:
            DeleteBacktestCapitalConfigOutputDTO: 刪除回測資金設定輸出 DTO
            
        Raises:
            BacktestNotFoundError: 資金設定不存在或不屬於該使用者
            BacktestValidationError: 權限不足
        """
        logger.info(f"DeleteBacktestCapitalConfigUseCase.execute - 開始刪除回測資金設定 config_id={config_id} user_id={user_id}")
        
        try:
            # 查詢現有的資金設定
            config = self.backtest_capital_config_repository.find_by_id(config_id, include_deleted=False)
            
            if config is None:
                logger.warn(f"DeleteBacktestCapitalConfigUseCase.execute - 資金設定不存在 config_id={config_id}")
                raise BacktestNotFoundError(f"資金設定不存在: {config_id}")
            
            # 驗證使用者權限（設定屬於該使用者）
            if config.user_id != user_id:
                logger.warn(f"DeleteBacktestCapitalConfigUseCase.execute - 權限不足 config_id={config_id} config_user_id={config.user_id} request_user_id={user_id}")
                raise BacktestValidationError(f"無權限刪除此資金設定: {config_id}")
            
            logger.info(f"DeleteBacktestCapitalConfigUseCase.execute - 找到資金設定 config_id={config_id}")
            
            # 執行軟刪除（設定 deleted_at）
            success = self.backtest_capital_config_repository.soft_delete(config_id)
            
            if not success:
                logger.error(f"DeleteBacktestCapitalConfigUseCase.execute - 軟刪除失敗 config_id={config_id}")
                raise BacktestNotFoundError(f"資金設定不存在: {config_id}")
            
            # 重新查詢以取得 deleted_at 時間
            deleted_config = self.backtest_capital_config_repository.find_by_id(config_id, include_deleted=True)
            
            if deleted_config is None or deleted_config.deleted_at is None:
                logger.error(f"DeleteBacktestCapitalConfigUseCase.execute - 刪除後查詢失敗 config_id={config_id}")
                raise BacktestNotFoundError(f"資金設定不存在: {config_id}")
            
            logger.info(f"DeleteBacktestCapitalConfigUseCase.execute - 成功刪除回測資金設定 id={config_id} deleted_at={deleted_config.deleted_at}")
            
            # 返回刪除結果
            return DeleteBacktestCapitalConfigOutputDTO(
                id=deleted_config.id,
                success=True,
                deleted_at=deleted_config.deleted_at
            )
            
        except (BacktestNotFoundError, BacktestValidationError):
            raise
        except Exception as e:
            logger.error(f"DeleteBacktestCapitalConfigUseCase.execute - 刪除失敗: {str(e)}")
            raise

