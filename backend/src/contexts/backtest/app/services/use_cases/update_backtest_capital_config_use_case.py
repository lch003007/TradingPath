"""
update_backtest_capital_config_use_case.py - 更新回測資金設定 Use Case
實作更新回測資金設定的業務邏輯
"""

from decimal import Decimal
from src.contexts.backtest.app.dtos.update_backtest_capital_config_dto import (
    UpdateBacktestCapitalConfigInputDTO,
    UpdateBacktestCapitalConfigOutputDTO
)
from src.contexts.backtest.domain.repositories.backtest_capital_config_repository import BacktestCapitalConfigRepository
from src.contexts.backtest.app.errors import BacktestValidationError, BacktestNotFoundError
from src.core.logger.logger import logger
from src.shared.decorators.error_handler import handle_app_errors


class UpdateBacktestCapitalConfigUseCase:
    """
    更新回測資金設定 Use Case
    
    流程：
    1. 查詢現有的資金設定
    2. 驗證使用者權限（設定屬於該使用者）
    3. 驗證輸入資料
    4. 更新設定欄位
    5. 儲存到 BacktestCapitalConfigRepository
    6. 返回更新結果
    
    錯誤：
    - BacktestNotFoundError: 資金設定不存在
    - BacktestValidationError: 資金設定資料驗證失敗或權限不足
    """
    
    def __init__(self, backtest_capital_config_repository: BacktestCapitalConfigRepository):
        """
        初始化 UpdateBacktestCapitalConfigUseCase
        
        Args:
            backtest_capital_config_repository: 回測資金設定儲存庫
        """
        self.backtest_capital_config_repository = backtest_capital_config_repository
    
    @handle_app_errors
    def execute(self, config_id: int, input_dto: UpdateBacktestCapitalConfigInputDTO, user_id: int) -> UpdateBacktestCapitalConfigOutputDTO:
        """
        執行更新回測資金設定流程
        
        Args:
            config_id: 資金設定 ID
            input_dto: 更新回測資金設定輸入 DTO
            user_id: 使用者 ID（從 JWT 取得）
            
        Returns:
            UpdateBacktestCapitalConfigOutputDTO: 更新回測資金設定輸出 DTO
            
        Raises:
            BacktestNotFoundError: 資金設定不存在或不屬於該使用者
            BacktestValidationError: 資金設定資料驗證失敗
        """
        logger.info(f"UpdateBacktestCapitalConfigUseCase.execute - 開始更新回測資金設定 config_id={config_id} user_id={user_id}")
        
        try:
            # 查詢現有的資金設定
            config = self.backtest_capital_config_repository.find_by_id(config_id, include_deleted=False)
            
            if config is None:
                logger.warn(f"UpdateBacktestCapitalConfigUseCase.execute - 資金設定不存在 config_id={config_id}")
                raise BacktestNotFoundError(f"資金設定不存在: {config_id}")
            
            # 驗證使用者權限（設定屬於該使用者）
            if config.user_id != user_id:
                logger.warn(f"UpdateBacktestCapitalConfigUseCase.execute - 權限不足 config_id={config_id} config_user_id={config.user_id} request_user_id={user_id}")
                raise BacktestValidationError(f"無權限更新此資金設定: {config_id}")
            
            logger.info(f"UpdateBacktestCapitalConfigUseCase.execute - 找到資金設定 config_id={config_id}")
            
            # 取得需要更新的欄位（排除 None 值）
            update_fields = input_dto.model_validate_for_update()
            
            if not update_fields:
                logger.warn(f"UpdateBacktestCapitalConfigUseCase.execute - 沒有需要更新的欄位 config_id={config_id}")
                raise BacktestValidationError("至少需要提供一個要更新的欄位（name 或 initial_capital）")
            
            # 更新設定欄位
            if "name" in update_fields:
                config.update_name(update_fields["name"])
                logger.info(f"UpdateBacktestCapitalConfigUseCase.execute - 更新名稱 config_id={config_id} new_name={update_fields['name']}")
            
            if "initial_capital" in update_fields:
                config.update_initial_capital(Decimal(str(update_fields["initial_capital"])))
                logger.info(f"UpdateBacktestCapitalConfigUseCase.execute - 更新初始資金 config_id={config_id} new_capital={update_fields['initial_capital']}")
            
            # 儲存到 BacktestCapitalConfigRepository
            saved_config = self.backtest_capital_config_repository.save(config)
            
            logger.info(f"UpdateBacktestCapitalConfigUseCase.execute - 成功更新回測資金設定 id={saved_config.id}")
            
            # 返回更新結果
            return UpdateBacktestCapitalConfigOutputDTO(
                id=saved_config.id,
                name=saved_config.name,
                initial_capital=saved_config.initial_capital,
                updated_at=saved_config.updated_at
            )
            
        except (BacktestNotFoundError, BacktestValidationError):
            raise
        except ValueError as e:
            logger.warn(f"UpdateBacktestCapitalConfigUseCase.execute - 驗證失敗: {str(e)}")
            raise BacktestValidationError(f"資金設定資料驗證失敗: {str(e)}")
        except Exception as e:
            logger.error(f"UpdateBacktestCapitalConfigUseCase.execute - 更新失敗: {str(e)}")
            raise

