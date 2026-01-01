"""
evaluate_buy_signal_use_case.py - 評估買入訊號 Use Case
實作評估買入訊號的業務邏輯
"""

from typing import Optional
from src.contexts.alert.app.dtos.evaluate_buy_signal_dto import (
    EvaluateBuySignalInputDTO,
    EvaluateBuySignalOutputDTO,
    StrategySignalDTO
)
from src.contexts.alert.app.errors import AlertValidationError, AlertOperationError
from src.contexts.alert.domain.entities.strategy_signal import StrategySignal
from src.contexts.alert.domain.entities.value_objects.signal_type import SignalType, SignalTypeEnum
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class StrategyEvaluationService:
    """
    策略評估服務介面
    
    用於評估策略條件並產生訊號
    實際實作應在 Infrastructure 層提供適配器，調用 StrategyLanguage Context
    """
    
    def evaluate_buy_signal(self, strategy_id: int, symbol: str) -> Optional[StrategySignal]:
        """
        評估買入訊號
        
        Args:
            strategy_id: 策略 ID（整數）
            symbol: 股票代碼
            
        Returns:
            策略訊號實體（如果產生訊號），否則為 None
            
        Raises:
            Exception: 評估訊號失敗
        """
        # TODO: 實際實作時需要調用 StrategyLanguage Context 的服務
        # 1. 取得策略的 parsed operator tree
        # 2. 填入技術指標 / derived fields
        # 3. 執行運算並判斷 BUY
        # 這裡先拋出異常，提示需要實作
        raise NotImplementedError(
            "StrategyEvaluationService.evaluate_buy_signal 需要實作。"
            "請在 Infrastructure 層提供適配器，調用 StrategyLanguage Context 的服務。"
        )
    
    def evaluate_sell_signal(self, strategy_id: int, symbol: str) -> Optional[StrategySignal]:
        """
        評估賣出訊號
        
        Args:
            strategy_id: 策略 ID（整數）
            symbol: 股票代碼
            
        Returns:
            策略訊號實體（如果產生訊號），否則為 None
            
        Raises:
            Exception: 評估訊號失敗
        """
        # TODO: 實際實作時需要調用 StrategyLanguage Context 的服務
        # 1. 取得策略的 parsed operator tree
        # 2. 填入技術指標 / derived fields
        # 3. 執行運算並判斷 SELL
        # 這裡先拋出異常，提示需要實作
        raise NotImplementedError(
            "StrategyEvaluationService.evaluate_sell_signal 需要實作。"
            "請在 Infrastructure 層提供適配器，調用 StrategyLanguage Context 的服務。"
        )


class EvaluateBuySignalUseCase:
    """
    評估買入訊號 Use Case
    
    流程：
    1. 向策略語言模組取得 parsed operator tree
    2. 填入技術指標 / derived fields
    3. 執行運算並判斷 BUY
    4. 若成立 → 回傳 StrategySignal
    
    錯誤：
    - AlertValidationError: 評估參數驗證失敗
    - AlertOperationError: 評估買入訊號操作失敗
    """
    
    def __init__(self, strategy_evaluation_service: StrategyEvaluationService):
        """
        初始化 EvaluateBuySignalUseCase
        
        Args:
            strategy_evaluation_service: 策略評估服務
        """
        self.strategy_evaluation_service = strategy_evaluation_service
    
    @handle_app_errors
    def execute(self, input_dto: EvaluateBuySignalInputDTO) -> EvaluateBuySignalOutputDTO:
        """
        執行評估買入訊號流程
        
        Args:
            input_dto: 評估買入訊號輸入 DTO
            
        Returns:
            EvaluateBuySignalOutputDTO: 評估買入訊號輸出 DTO
            
        Raises:
            AlertValidationError: 評估參數驗證失敗
            AlertOperationError: 評估買入訊號操作失敗
        """
        logger.info(f"EvaluateBuySignalUseCase.execute - 開始評估買入訊號 strategy_id={input_dto.strategy_id} symbol={input_dto.symbol}")
        
        try:
            # 驗證輸入資料（DTO的Pydantic驗證已經處理了ID必須是正整數）
            if input_dto.strategy_id is None or input_dto.strategy_id <= 0:
                raise AlertValidationError("策略 ID 不可為空且必須是正整數")
            
            if not input_dto.symbol or not input_dto.symbol.strip():
                raise AlertValidationError("股票代碼不可為空")
            
            # 向策略語言模組取得 parsed operator tree、填入技術指標 / derived fields、執行運算並判斷 BUY
            try:
                signal = self.strategy_evaluation_service.evaluate_buy_signal(
                    strategy_id=input_dto.strategy_id,
                    symbol=input_dto.symbol
                )
                
                if signal is None:
                    logger.info(f"EvaluateBuySignalUseCase.execute - 未產生買入訊號 strategy_id={input_dto.strategy_id} symbol={input_dto.symbol}")
                    return EvaluateBuySignalOutputDTO(signal=None)
                
                # 驗證訊號類型為 BUY
                if not signal.is_buy_signal():
                    logger.warn(f"EvaluateBuySignalUseCase.execute - 訊號類型不是 BUY signal_type={signal.signal_type}")
                    raise AlertOperationError("評估結果不是買入訊號")
                
                logger.info(f"EvaluateBuySignalUseCase.execute - 成功產生買入訊號 strategy_id={input_dto.strategy_id} symbol={input_dto.symbol}")
                
                # 將 Domain Entity 轉換為 DTO
                signal_dto = StrategySignalDTO(
                    strategy_id=signal.strategy_id,
                    symbol=signal.symbol,
                    signal_type=str(signal.signal_type),
                    timestamp=signal.timestamp.isoformat()
                )
                
                # 若成立 → 回傳 StrategySignal
                return EvaluateBuySignalOutputDTO(signal=signal_dto)
                
            except NotImplementedError:
                raise
            except Exception as e:
                logger.error(f"EvaluateBuySignalUseCase.execute - 評估訊號失敗: {str(e)}")
                raise AlertOperationError(f"評估買入訊號失敗: {str(e)}")
            
        except (AlertValidationError, AlertOperationError):
            # 重新拋出應用層錯誤
            raise
        except Exception as e:
            logger.error(f"EvaluateBuySignalUseCase.execute - 未預期的錯誤: {str(e)}")
            raise AlertOperationError(f"評估買入訊號失敗: {str(e)}")

