"""
get_backtest_capital_configs_use_case.py - 取得回測資金設定列表 Use Case
實作取得使用者所有回測資金設定的業務邏輯
"""

from src.contexts.backtest.app.dtos.get_backtest_capital_configs_dto import (
    GetBacktestCapitalConfigsOutputDTO,
    BacktestCapitalConfigItemDTO
)
from src.contexts.backtest.app.errors import BacktestOperationError
from src.contexts.backtest.domain.repositories.backtest_capital_config_repository import BacktestCapitalConfigRepository
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class GetBacktestCapitalConfigsUseCase:
    """
    取得回測資金設定列表 Use Case
    
    流程：
    1. 根據 user_id 查詢所有未刪除的回測資金設定
    2. 轉換為輸出 DTO 列表
    
    錯誤：
    - BacktestOperationError: 查詢操作失敗
    """
    
    def __init__(self, backtest_capital_config_repository: BacktestCapitalConfigRepository):
        """
        初始化 GetBacktestCapitalConfigsUseCase
        
        Args:
            backtest_capital_config_repository: 回測資金設定儲存庫
        """
        self.backtest_capital_config_repository = backtest_capital_config_repository
    
    @handle_app_errors
    def execute(self, user_id: int) -> GetBacktestCapitalConfigsOutputDTO:
        """
        執行取得回測資金設定列表流程
        
        Args:
            user_id: 使用者 ID（整數）
            
        Returns:
            GetBacktestCapitalConfigsOutputDTO: 回測資金設定列表輸出 DTO
            
        Raises:
            BacktestOperationError: 查詢操作失敗
        """
        logger.info(f"GetBacktestCapitalConfigsUseCase.execute - 開始查詢回測資金設定列表 user_id={user_id}")
        
        try:
            # 驗證 user_id
            if not user_id or user_id <= 0:
                raise BacktestOperationError("User ID must be a positive integer")
            
            # 查詢所有未刪除的回測資金設定
            configs = self.backtest_capital_config_repository.find_by_user_id(user_id, include_deleted=False)
            
            # 轉換為輸出 DTO 列表
            config_items = [
                BacktestCapitalConfigItemDTO(
                    id=config.id,
                    name=config.name,
                    initial_capital=config.initial_capital,
                    created_at=config.created_at
                )
                for config in configs
            ]
            
            logger.info(f"GetBacktestCapitalConfigsUseCase.execute - 成功查詢到 {len(config_items)} 筆回測資金設定 user_id={user_id}")
            
            return GetBacktestCapitalConfigsOutputDTO(configs=config_items)
            
        except BacktestOperationError:
            raise
        except Exception as e:
            logger.error(f"GetBacktestCapitalConfigsUseCase.execute - 未預期的錯誤: {str(e)}")
            raise BacktestOperationError(f"查詢回測資金設定列表失敗: {str(e)}")

