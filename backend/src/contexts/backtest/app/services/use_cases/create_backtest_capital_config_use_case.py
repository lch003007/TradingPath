"""
create_backtest_capital_config_use_case.py - 創建回測資金設定 Use Case
實作創建回測資金設定的業務邏輯
"""

from decimal import Decimal
from src.contexts.backtest.app.dtos.create_backtest_capital_config_dto import (
    CreateBacktestCapitalConfigInputDTO,
    CreateBacktestCapitalConfigOutputDTO
)
from src.contexts.backtest.domain.entities.backtest_capital_config import BacktestCapitalConfig
from src.contexts.backtest.domain.repositories.backtest_capital_config_repository import BacktestCapitalConfigRepository
from src.contexts.backtest.app.errors import BacktestValidationError
from src.core.logger.logger import logger
from src.shared.decorators.error_handler import handle_app_errors


class CreateBacktestCapitalConfigUseCase:
    """
    創建回測資金設定 Use Case
    
    流程：
    1. 驗證輸入資料
    2. 建立 BacktestCapitalConfig entity
    3. 儲存到 BacktestCapitalConfigRepository
    4. 返回創建結果
    
    錯誤：
    - BacktestValidationError: 資金設定資料驗證失敗
    """
    
    def __init__(self, backtest_capital_config_repository: BacktestCapitalConfigRepository):
        """
        初始化 CreateBacktestCapitalConfigUseCase
        
        Args:
            backtest_capital_config_repository: 回測資金設定儲存庫
        """
        self.backtest_capital_config_repository = backtest_capital_config_repository
    
    @handle_app_errors
    def execute(self, input_dto: CreateBacktestCapitalConfigInputDTO, user_id: int) -> CreateBacktestCapitalConfigOutputDTO:
        """
        執行創建回測資金設定流程
        
        Args:
            input_dto: 創建回測資金設定輸入 DTO
            user_id: 使用者 ID（從 JWT 取得）
            
        Returns:
            CreateBacktestCapitalConfigOutputDTO: 創建回測資金設定輸出 DTO
            
        Raises:
            BacktestValidationError: 資金設定資料驗證失敗
        """
        logger.info(f"CreateBacktestCapitalConfigUseCase.execute - 開始創建回測資金設定 user_id={user_id} name={input_dto.name} initial_capital={input_dto.initial_capital}")
        
        try:
            # 建立 BacktestCapitalConfig entity
            config = BacktestCapitalConfig.create(
                user_id=user_id,
                name=input_dto.name,
                initial_capital=Decimal(str(input_dto.initial_capital))
            )
            
            logger.info(f"CreateBacktestCapitalConfigUseCase.execute - 已建立 BacktestCapitalConfig entity id={config.id}")
            
            # 儲存到 BacktestCapitalConfigRepository
            saved_config = self.backtest_capital_config_repository.save(config)
            
            logger.info(f"CreateBacktestCapitalConfigUseCase.execute - 成功創建回測資金設定 id={saved_config.id}")
            
            # 返回創建結果
            return CreateBacktestCapitalConfigOutputDTO(
                id=saved_config.id,
                name=saved_config.name,
                initial_capital=saved_config.initial_capital,
                created_at=saved_config.created_at
            )
            
        except ValueError as e:
            logger.warn(f"CreateBacktestCapitalConfigUseCase.execute - 驗證失敗: {str(e)}")
            raise BacktestValidationError(f"資金設定資料驗證失敗: {str(e)}")
        except Exception as e:
            logger.error(f"CreateBacktestCapitalConfigUseCase.execute - 創建失敗: {str(e)}")
            raise

