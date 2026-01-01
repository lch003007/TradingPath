"""
evaluate_sell_signal_use_case.py - 評估賣出訊號 Use Case
實作評估賣出訊號的業務邏輯
"""

from typing import Optional
from src.contexts.alert.app.dtos.evaluate_sell_signal_dto import (
    EvaluateSellSignalInputDTO,
    EvaluateSellSignalOutputDTO,
    StrategySignalDTO
)
from src.contexts.alert.app.errors import AlertValidationError, AlertOperationError
from src.contexts.alert.domain.entities.strategy_signal import StrategySignal
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors
from .evaluate_buy_signal_use_case import StrategyEvaluationService


class EvaluateSellSignalUseCase:
    """
    評估賣出訊號 Use Case
    
    流程：
    1. 向策略語言模組取得 parsed operator tree
    2. 填入技術指標 / derived fields
    3. 執行運算並判斷 SELL
    4. 若成立 → 回傳 StrategySignal
    
    錯誤：
    - AlertValidationError: 評估參數驗證失敗
    - AlertOperationError: 評估賣出訊號操作失敗
    """
    
    def __init__(self, strategy_evaluation_service: StrategyEvaluationService):
        """
        初始化 EvaluateSellSignalUseCase
        
        Args:
            strategy_evaluation_service: 策略評估服務
        """
        self.strategy_evaluation_service = strategy_evaluation_service
    
    @handle_app_errors
    def execute(self, input_dto: EvaluateSellSignalInputDTO) -> EvaluateSellSignalOutputDTO:
        """
        執行評估賣出訊號流程
        
        Args:
            input_dto: 評估賣出訊號輸入 DTO
            
        Returns:
            EvaluateSellSignalOutputDTO: 評估賣出訊號輸出 DTO
            
        Raises:
            AlertValidationError: 評估參數驗證失敗
            AlertOperationError: 評估賣出訊號操作失敗
        """
        logger.info(f"EvaluateSellSignalUseCase.execute - 開始評估賣出訊號 strategy_id={input_dto.strategy_id} symbol={input_dto.symbol}")
        
        try:
            # 驗證輸入資料（DTO的Pydantic驗證已經處理了ID必須是正整數）
            if input_dto.strategy_id is None or input_dto.strategy_id <= 0:
                raise AlertValidationError("策略 ID 不可為空且必須是正整數")
            
            if not input_dto.symbol or not input_dto.symbol.strip():
                raise AlertValidationError("股票代碼不可為空")
            
            # 向策略語言模組取得 parsed operator tree、填入技術指標 / derived fields、執行運算並判斷 SELL
            try:
                signal = self.strategy_evaluation_service.evaluate_sell_signal(
                    strategy_id=input_dto.strategy_id,
                    symbol=input_dto.symbol
                )
                
                if signal is None:
                    logger.info(f"EvaluateSellSignalUseCase.execute - 未產生賣出訊號 strategy_id={input_dto.strategy_id} symbol={input_dto.symbol}")
                    return EvaluateSellSignalOutputDTO(signal=None)
                
                # 驗證訊號類型為 SELL
                if not signal.is_sell_signal():
                    logger.warn(f"EvaluateSellSignalUseCase.execute - 訊號類型不是 SELL signal_type={signal.signal_type}")
                    raise AlertOperationError("評估結果不是賣出訊號")
                
                logger.info(f"EvaluateSellSignalUseCase.execute - 成功產生賣出訊號 strategy_id={input_dto.strategy_id} symbol={input_dto.symbol}")
                
                # 將 Domain Entity 轉換為 DTO
                signal_dto = StrategySignalDTO(
                    strategy_id=signal.strategy_id,
                    symbol=signal.symbol,
                    signal_type=str(signal.signal_type),
                    timestamp=signal.timestamp.isoformat()
                )
                
                # 若成立 → 回傳 StrategySignal
                return EvaluateSellSignalOutputDTO(signal=signal_dto)
                
            except NotImplementedError:
                raise
            except Exception as e:
                logger.error(f"EvaluateSellSignalUseCase.execute - 評估訊號失敗: {str(e)}")
                raise AlertOperationError(f"評估賣出訊號失敗: {str(e)}")
            
        except (AlertValidationError, AlertOperationError):
            # 重新拋出應用層錯誤
            raise
        except Exception as e:
            logger.error(f"EvaluateSellSignalUseCase.execute - 未預期的錯誤: {str(e)}")
            raise AlertOperationError(f"評估賣出訊號失敗: {str(e)}")


