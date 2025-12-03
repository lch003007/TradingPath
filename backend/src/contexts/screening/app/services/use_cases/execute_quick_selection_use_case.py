"""
execute_quick_selection_use_case.py - 執行快速選股 Use Case
實作快速選股的業務邏輯
"""

from typing import List, Dict, Any
from src.contexts.screening.app.dtos.execute_quick_selection_dto import (
    ExecuteQuickSelectionInputDTO,
    ExecuteQuickSelectionOutputDTO
)
from src.contexts.screening.app.errors import ScreeningOperationError, ScreeningValidationError
from src.contexts.screening.domain.services.market_data_service import MarketDataService
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class ExecuteQuickSelectionUseCase:
    """
    執行快速選股 Use Case
    
    流程：
    1. 使用 MarketDataService.getUniverse 取得股票清單
    2. 依 filters 進行條件比對
    3. 回傳符合條件的 symbols
    
    錯誤：
    - ScreeningValidationError: 篩選條件驗證失敗
    - ScreeningOperationError: 快速選股操作失敗
    """
    
    def __init__(self, market_data_service: MarketDataService):
        """
        初始化 ExecuteQuickSelectionUseCase
        
        Args:
            market_data_service: 市場資料服務
        """
        self.market_data_service = market_data_service
    
    @handle_app_errors
    def execute(self, input_dto: ExecuteQuickSelectionInputDTO) -> ExecuteQuickSelectionOutputDTO:
        """
        執行快速選股流程
        
        Args:
            input_dto: 執行快速選股輸入 DTO
            
        Returns:
            ExecuteQuickSelectionOutputDTO: 執行快速選股輸出 DTO
            
        Raises:
            ScreeningValidationError: 篩選條件驗證失敗
            ScreeningOperationError: 快速選股操作失敗
        """
        logger.info(f"ExecuteQuickSelectionUseCase.execute - 開始執行快速選股 filters={input_dto.filters}")
        
        try:
            # 驗證篩選條件
            if not input_dto.filters:
                logger.warn("ExecuteQuickSelectionUseCase.execute - 篩選條件為空")
                raise ScreeningValidationError("篩選條件不能為空")
            
            # 使用 MarketDataService.getUniverse 取得股票清單
            universe = self.market_data_service.get_universe(input_dto.filters)
            
            if not universe:
                logger.info("ExecuteQuickSelectionUseCase.execute - 未找到符合條件的股票")
                return ExecuteQuickSelectionOutputDTO(symbols=[])
            
            logger.info(f"ExecuteQuickSelectionUseCase.execute - 成功執行快速選股，找到 {len(universe)} 支股票")
            
            # 回傳符合條件的 symbols
            return ExecuteQuickSelectionOutputDTO(symbols=universe)
            
        except ScreeningValidationError:
            raise
        except Exception as e:
            logger.error(f"ExecuteQuickSelectionUseCase.execute - 未預期的錯誤: {str(e)}")
            raise ScreeningOperationError(f"執行快速選股失敗: {str(e)}")


