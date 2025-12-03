"""
evaluate_strategy_condition_use_case.py - 評估策略條件 Use Case
實作評估策略條件的業務邏輯
"""

from src.contexts.strategy_language.app.dtos.evaluate_strategy_condition_dto import (
    EvaluateStrategyConditionInputDTO,
    EvaluateStrategyConditionOutputDTO,
)
from src.contexts.strategy_language.app.errors import StrategyConditionEvaluationError
from src.contexts.strategy_language.domain.repositories.condition_repository import ConditionRepository
from src.contexts.strategy_language.domain.services.indicator_engine_service import IndicatorEngineService
from src.contexts.strategy_language.domain.services.market_data_service import MarketDataService
from src.contexts.strategy_language.domain.entities.value_objects.strategy_operand import OperandType
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class EvaluateStrategyConditionUseCase:
    """
    評估策略條件 Use Case
    
    流程：
    1. 讀取 StrategyCondition
    2. 若 Operand.type = INDICATOR → 呼叫 IndicatorEngineService.getIndicatorValues
    3. 若 Operand.type = FIELD → 呼叫 MarketDataService.getFieldValue
    4. 若 Operand.type = CONSTANT → 直接解析數值
    5. 依運算子執行布林比較
    6. 回傳布林值
    
    錯誤：
    - StrategyConditionEvaluationError: 條件評估失敗
    """
    
    def __init__(
        self,
        condition_repository: ConditionRepository,
        indicator_engine_service: IndicatorEngineService,
        market_data_service: MarketDataService
    ):
        """
        初始化 EvaluateStrategyConditionUseCase
        
        Args:
            condition_repository: 條件儲存庫
            indicator_engine_service: 指標引擎服務
            market_data_service: 市場資料服務
        """
        self.condition_repository = condition_repository
        self.indicator_engine_service = indicator_engine_service
        self.market_data_service = market_data_service
    
    def _get_operand_value(
        self,
        operand,
        strategy_id: str,
        symbol: str
    ) -> float:
        """
        取得運算元的值
        
        Args:
            operand: 策略運算元
            strategy_id: 策略 ID
            symbol: 股票代碼
            
        Returns:
            float: 運算元的值
            
        Raises:
            StrategyConditionEvaluationError: 取得運算元值失敗
        """
        try:
            if operand.type == OperandType.CONSTANT:
                # 常數類型：直接解析數值
                return operand.get_numeric_value()
            
            elif operand.type == OperandType.INDICATOR:
                # 指標類型：呼叫 IndicatorEngineService
                return self.indicator_engine_service.get_indicator_values(
                    strategy_id=strategy_id,
                    symbol=symbol,
                    operand=operand
                )
            
            elif operand.type == OperandType.FIELD:
                # 欄位類型：呼叫 MarketDataService
                return self.market_data_service.get_field_value(
                    symbol=symbol,
                    field_name=operand.value
                )
            
            else:
                raise StrategyConditionEvaluationError(f"不支援的運算元類型: {operand.type}")
                
        except ValueError as e:
            logger.error(f"EvaluateStrategyConditionUseCase._get_operand_value - 取得運算元值失敗: {str(e)}")
            raise StrategyConditionEvaluationError(f"取得運算元值失敗: {str(e)}")
        except Exception as e:
            logger.error(f"EvaluateStrategyConditionUseCase._get_operand_value - 未預期的錯誤: {str(e)}")
            raise StrategyConditionEvaluationError(f"取得運算元值失敗: {str(e)}")
    
    def _evaluate_comparison(
        self,
        operator_code: str,
        left_value: float,
        right_value: float
    ) -> bool:
        """
        執行比較運算
        
        Args:
            operator_code: 運算子代碼
            left_value: 左運算元值
            right_value: 右運算元值
            
        Returns:
            bool: 比較結果
        """
        if operator_code == "GT":
            return left_value > right_value
        elif operator_code == "GTE":
            return left_value >= right_value
        elif operator_code == "LT":
            return left_value < right_value
        elif operator_code == "LTE":
            return left_value <= right_value
        elif operator_code == "EQ":
            return abs(left_value - right_value) < 1e-9  # 浮點數比較
        elif operator_code == "NEQ":
            return abs(left_value - right_value) >= 1e-9
        else:
            raise StrategyConditionEvaluationError(f"不支援的比較運算子: {operator_code}")
    
    @handle_app_errors
    def execute(self, input_dto: EvaluateStrategyConditionInputDTO) -> EvaluateStrategyConditionOutputDTO:
        """
        執行評估策略條件流程
        
        Args:
            input_dto: 評估策略條件輸入 DTO
            
        Returns:
            EvaluateStrategyConditionOutputDTO: 評估策略條件輸出 DTO
            
        Raises:
            StrategyConditionEvaluationError: 條件評估失敗
        """
        logger.info(
            f"EvaluateStrategyConditionUseCase.execute - "
            f"開始評估條件 condition_id={input_dto.condition_id} symbol={input_dto.symbol}"
        )
        
        try:
            # 1. 讀取 StrategyCondition
            condition = self.condition_repository.find_by_id(input_dto.condition_id)
            if not condition:
                error_msg = f"找不到條件: {input_dto.condition_id}"
                logger.error(f"EvaluateStrategyConditionUseCase.execute - {error_msg}")
                raise StrategyConditionEvaluationError(error_msg)
            
            # 2. 取得左右運算元的值
            left_value = self._get_operand_value(
                operand=condition.left_operand,
                strategy_id=condition.strategy_id,
                symbol=input_dto.symbol
            )
            
            right_value = self._get_operand_value(
                operand=condition.right_operand,
                strategy_id=condition.strategy_id,
                symbol=input_dto.symbol
            )
            
            # 3. 依運算子執行比較
            result = self._evaluate_comparison(
                operator_code=condition.operator.code,
                left_value=left_value,
                right_value=right_value
            )
            
            logger.info(
                f"EvaluateStrategyConditionUseCase.execute - "
                f"成功評估條件 condition_id={input_dto.condition_id} result={result} "
                f"left_value={left_value} {condition.operator.symbol} right_value={right_value}"
            )
            
            return EvaluateStrategyConditionOutputDTO(result=result)
            
        except StrategyConditionEvaluationError:
            raise
        except Exception as e:
            logger.error(f"EvaluateStrategyConditionUseCase.execute - 未預期的錯誤: {str(e)}")
            raise StrategyConditionEvaluationError(f"評估條件失敗: {str(e)}")


