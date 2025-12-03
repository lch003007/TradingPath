"""
calculate_derived_field_use_case.py - 計算衍生欄位 Use Case
實作計算衍生欄位的業務邏輯
"""

from datetime import datetime
from src.contexts.indicator_engine.app.dtos.calculate_derived_field_dto import (
    CalculateDerivedFieldInputDTO,
    CalculateDerivedFieldOutputDTO
)
from src.contexts.indicator_engine.app.errors import DerivedFieldCalculationError
from src.contexts.indicator_engine.domain.repositories.derived_field_repository import DerivedFieldRepository
from src.contexts.indicator_engine.domain.entities.derived_field import DerivedField
from src.contexts.indicator_engine.domain.entities.value_objects import DerivedFieldExpression
from src.contexts.indicator_engine.domain.errors import DerivedFieldExpressionError
from src.contexts.market_data.domain.repositories.kline_repository import KlineRepository
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class CalculateDerivedFieldUseCase:
    """
    計算衍生欄位 Use Case
    
    流程：
    1. 接收 symbol、date、fieldName、expression
    2. 解析 DerivedFieldExpression
    3. 取得計算所需的 K 線或其他欄位資料
    4. 計算結果並保存至 DerivedFieldRepository
    5. 回傳 DerivedField value
    
    錯誤：
    - DerivedFieldCalculationError: 衍生欄位計算失敗
    """
    
    def __init__(
        self,
        derived_field_repository: DerivedFieldRepository,
        kline_repository: KlineRepository
    ):
        """
        初始化 CalculateDerivedFieldUseCase
        
        Args:
            derived_field_repository: 衍生欄位儲存庫
            kline_repository: K 線儲存庫（用於取得計算所需的 K 線資料）
        """
        self.derived_field_repository = derived_field_repository
        self.kline_repository = kline_repository
    
    def _evaluate_expression(
        self,
        expression: str,
        kline_data: dict
    ) -> float:
        """
        評估表達式並計算結果
        
        Args:
            expression: 計算表達式（例如 "close / open - 1"）
            kline_data: K 線資料字典（包含 open, high, low, close, volume 等欄位）
            
        Returns:
            計算結果值
            
        Raises:
            DerivedFieldCalculationError: 表達式計算失敗
        """
        try:
            # 建立安全的執行環境（僅允許數學運算和 K 線欄位）
            safe_dict = {
                'open': kline_data.get('open', 0),
                'high': kline_data.get('high', 0),
                'low': kline_data.get('low', 0),
                'close': kline_data.get('close', 0),
                'volume': kline_data.get('volume', 0),
                '__builtins__': {
                    'abs': abs,
                    'min': min,
                    'max': max,
                    'round': round,
                    'pow': pow
                }
            }
            
            # 執行表達式
            result = eval(expression, {"__builtins__": {}}, safe_dict)
            
            if not isinstance(result, (int, float)):
                raise DerivedFieldCalculationError(f"表達式計算結果不是數值: {result}")
            
            return float(result)
            
        except NameError as e:
            logger.error(f"CalculateDerivedFieldUseCase._evaluate_expression - 變數不存在: {str(e)}")
            raise DerivedFieldCalculationError(f"表達式中包含未定義的變數: {str(e)}")
        except SyntaxError as e:
            logger.error(f"CalculateDerivedFieldUseCase._evaluate_expression - 表達式語法錯誤: {str(e)}")
            raise DerivedFieldCalculationError(f"表達式語法錯誤: {str(e)}")
        except Exception as e:
            logger.error(f"CalculateDerivedFieldUseCase._evaluate_expression - 計算表達式時發生錯誤: {str(e)}")
            raise DerivedFieldCalculationError(f"計算表達式失敗: {str(e)}")
    
    @handle_app_errors
    def execute(self, input_dto: CalculateDerivedFieldInputDTO) -> CalculateDerivedFieldOutputDTO:
        """
        執行計算衍生欄位流程
        
        Args:
            input_dto: 計算衍生欄位輸入 DTO
            
        Returns:
            CalculateDerivedFieldOutputDTO: 計算衍生欄位輸出 DTO
            
        Raises:
            DerivedFieldCalculationError: 衍生欄位計算失敗
        """
        logger.info(
            f"CalculateDerivedFieldUseCase.execute - "
            f"開始計算衍生欄位 symbol={input_dto.symbol} date={input_dto.date} "
            f"field_name={input_dto.field_name}"
        )
        
        try:
            # 1. 解析 DerivedFieldExpression
            expression_vo = DerivedFieldExpression(raw=input_dto.expression)
            if expression_vo.is_empty():
                raise DerivedFieldCalculationError("表達式不能為空")
            
            # 2. 取得指定日期的 K 線資料
            kline = self.kline_repository.find_by_symbol_and_date(
                symbol=input_dto.symbol,
                date=input_dto.date
            )
            
            if not kline:
                raise DerivedFieldCalculationError(
                    f"無法找到股票 {input_dto.symbol} 在 {input_dto.date} 的 K 線資料"
                )
            
            # 3. 建立 K 線資料字典供表達式使用
            kline_data = {
                'open': kline.open,
                'high': kline.high,
                'low': kline.low,
                'close': kline.close,
                'volume': kline.volume
            }
            
            # 4. 計算衍生欄位值
            field_value = self._evaluate_expression(
                expression=expression_vo.raw,
                kline_data=kline_data
            )
            
            # 5. 建立 DerivedField Entity
            computed_at = datetime.now()
            derived_field = DerivedField.create(
                name=input_dto.field_name,
                expression=input_dto.expression,
                value=field_value,
                computed_at=computed_at
            )
            
            # 6. 保存至 Repository
            # 注意：需要使用 save_with_symbol_and_date 方法
            if hasattr(self.derived_field_repository, 'save_with_symbol_and_date'):
                self.derived_field_repository.save_with_symbol_and_date(
                    symbol=input_dto.symbol,
                    date=input_dto.date,
                    derived_field=derived_field
                )
            else:
                logger.warn(
                    f"CalculateDerivedFieldUseCase.execute - "
                    f"DerivedFieldRepository 不支援 save_with_symbol_and_date，無法保存"
                )
            
            logger.info(
                f"CalculateDerivedFieldUseCase.execute - "
                f"成功計算衍生欄位 symbol={input_dto.symbol} field_name={input_dto.field_name} value={field_value}"
            )
            
            return CalculateDerivedFieldOutputDTO(value=field_value)
            
        except DerivedFieldExpressionError as e:
            logger.error(f"CalculateDerivedFieldUseCase.execute - DerivedFieldExpressionError: {str(e)}")
            raise DerivedFieldCalculationError(f"衍生欄位表達式錯誤: {str(e)}")
        except DerivedFieldCalculationError:
            raise
        except Exception as e:
            logger.error(f"CalculateDerivedFieldUseCase.execute - 未預期的錯誤: {str(e)}")
            raise DerivedFieldCalculationError(f"計算衍生欄位失敗: {str(e)}")








