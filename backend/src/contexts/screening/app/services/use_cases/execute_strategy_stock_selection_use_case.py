"""
execute_strategy_stock_selection_use_case.py - 執行策略選股 Use Case
實作策略選股的業務邏輯
"""

from typing import List
from src.contexts.screening.app.dtos.execute_strategy_stock_selection_dto import (
    ExecuteStrategyStockSelectionInputDTO,
    ExecuteStrategyStockSelectionOutputDTO
)
from src.contexts.screening.app.errors import ScreeningOperationError, ScreeningValidationError
from src.contexts.screening.domain.services.market_data_service import MarketDataService
from src.contexts.screening.domain.services.strategy_language_service import StrategyLanguageService
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class ExecuteStrategyStockSelectionUseCase:
    """
    執行策略選股 Use Case
    
    流程：
    1. 使用 MarketDataService.getUniverse 取得股票 universe
    2. 逐一呼叫 StrategyLanguageService.evaluateStrategy(symbol)
    3. 若策略條件成立 → 加入結果
    4. 回傳 symbols
    
    錯誤：
    - ScreeningValidationError: 策略參數驗證失敗
    - ScreeningOperationError: 策略選股操作失敗
    """
    
    def __init__(
        self,
        market_data_service: MarketDataService,
        strategy_language_service: StrategyLanguageService
    ):
        """
        初始化 ExecuteStrategyStockSelectionUseCase
        
        Args:
            market_data_service: 市場資料服務
            strategy_language_service: 策略語言服務
        """
        self.market_data_service = market_data_service
        self.strategy_language_service = strategy_language_service
    
    @handle_app_errors
    def execute(self, input_dto: ExecuteStrategyStockSelectionInputDTO) -> ExecuteStrategyStockSelectionOutputDTO:
        """
        執行策略選股流程
        
        Args:
            input_dto: 執行策略選股輸入 DTO
            
        Returns:
            ExecuteStrategyStockSelectionOutputDTO: 執行策略選股輸出 DTO
            
        Raises:
            ScreeningValidationError: 策略參數驗證失敗
            ScreeningOperationError: 策略選股操作失敗
        """
        logger.info(f"ExecuteStrategyStockSelectionUseCase.execute - 開始執行策略選股 strategy_id={input_dto.strategy_id} parameters={input_dto.parameters}")
        
        try:
            # 驗證策略 ID
            if not input_dto.strategy_id or not input_dto.strategy_id.strip():
                logger.warn("ExecuteStrategyStockSelectionUseCase.execute - 策略 ID 為空")
                raise ScreeningValidationError("策略 ID 不能為空")
            
            # 使用 MarketDataService.getUniverse 取得股票 universe
            # 注意：這裡使用空的 filters 來取得所有股票，實際使用時可能需要根據需求調整
            universe = self.market_data_service.get_universe({})
            
            if not universe:
                logger.info("ExecuteStrategyStockSelectionUseCase.execute - 未找到股票 universe")
                return ExecuteStrategyStockSelectionOutputDTO(symbols=[])
            
            # 逐一呼叫 StrategyLanguageService.evaluateStrategy(symbol)
            matching_symbols: List[str] = []
            for symbol in universe:
                try:
                    # 評估策略對該股票的適用性
                    is_satisfied = self.strategy_language_service.evaluate_strategy(
                        strategy_id=input_dto.strategy_id,
                        symbol=symbol,
                        parameters=input_dto.parameters
                    )
                    
                    # 若策略條件成立 → 加入結果
                    if is_satisfied:
                        matching_symbols.append(symbol)
                        
                except Exception as e:
                    logger.warn(f"ExecuteStrategyStockSelectionUseCase.execute - 評估策略失敗 symbol={symbol} error={str(e)}")
                    # 繼續處理下一個股票，不中斷整個流程
                    continue
            
            logger.info(f"ExecuteStrategyStockSelectionUseCase.execute - 成功執行策略選股，找到 {len(matching_symbols)} 支符合條件的股票")
            
            # 回傳 symbols
            return ExecuteStrategyStockSelectionOutputDTO(symbols=matching_symbols)
            
        except ScreeningValidationError:
            raise
        except Exception as e:
            logger.error(f"ExecuteStrategyStockSelectionUseCase.execute - 未預期的錯誤: {str(e)}")
            raise ScreeningOperationError(f"執行策略選股失敗: {str(e)}")


