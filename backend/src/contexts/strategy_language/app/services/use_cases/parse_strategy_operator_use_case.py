"""
parse_strategy_operator_use_case.py - 解析策略運算子 Use Case
實作解析策略運算子的業務邏輯
"""

from src.contexts.strategy_language.app.dtos.parse_strategy_operator_dto import (
    ParseStrategyOperatorInputDTO,
    ParseStrategyOperatorOutputDTO,
    StrategyOperatorDTO,
)
from src.contexts.strategy_language.app.errors import StrategyOperatorParsingError
from src.contexts.strategy_language.domain.entities.value_objects.strategy_operator import (
    StrategyOperator,
    OperatorCode,
)
from src.contexts.strategy_language.domain.errors import InvalidOperatorError
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class ParseStrategyOperatorUseCase:
    """
    解析策略運算子 Use Case
    
    流程：
    1. 解析 operator 字串
    2. 比對已知運算子表
    3. 無效則拋出 InvalidOperatorError
    4. 回傳 StrategyOperator
    
    錯誤：
    - StrategyOperatorParsingError: 運算子解析失敗
    """
    
    def __init__(self):
        """
        初始化 ParseStrategyOperatorUseCase
        """
        # 運算子映射表
        self._operator_map = {
            "GT": {"symbol": ">", "description": "大於"},
            "GTE": {"symbol": ">=", "description": "大於等於"},
            "LT": {"symbol": "<", "description": "小於"},
            "LTE": {"symbol": "<=", "description": "小於等於"},
            "EQ": {"symbol": "==", "description": "等於"},
            "NEQ": {"symbol": "!=", "description": "不等於"},
            "AND": {"symbol": "AND", "description": "邏輯與"},
            "OR": {"symbol": "OR", "description": "邏輯或"},
            "NOT": {"symbol": "NOT", "description": "邏輯非"},
        }
    
    @handle_app_errors
    def execute(self, input_dto: ParseStrategyOperatorInputDTO) -> ParseStrategyOperatorOutputDTO:
        """
        執行解析策略運算子流程
        
        Args:
            input_dto: 解析策略運算子輸入 DTO
            
        Returns:
            ParseStrategyOperatorOutputDTO: 解析策略運算子輸出 DTO
            
        Raises:
            StrategyOperatorParsingError: 運算子解析失敗
        """
        logger.info(
            f"ParseStrategyOperatorUseCase.execute - "
            f"開始解析運算子 operator_str={input_dto.operator_str}"
        )
        
        try:
            # 1. 標準化運算子字串（轉為大寫並去除空白）
            operator_str = input_dto.operator_str.strip().upper()
            
            # 2. 比對已知運算子表
            if operator_str not in self._operator_map:
                valid_operators = ", ".join(self._operator_map.keys())
                error_msg = f"無效的運算子: {input_dto.operator_str}。有效的運算子: {valid_operators}"
                logger.error(f"ParseStrategyOperatorUseCase.execute - {error_msg}")
                raise StrategyOperatorParsingError(error_msg)
            
            # 3. 建立 StrategyOperator 值物件
            operator_info = self._operator_map[operator_str]
            try:
                operator = StrategyOperator(
                    code=operator_str,
                    symbol=operator_info["symbol"],
                    description=operator_info["description"]
                )
            except ValueError as e:
                logger.error(f"ParseStrategyOperatorUseCase.execute - 建立 StrategyOperator 失敗: {str(e)}")
                raise StrategyOperatorParsingError(f"建立運算子失敗: {str(e)}")
            
            # 4. 轉換為 DTO
            operator_dto = StrategyOperatorDTO(
                code=operator.code,
                symbol=operator.symbol,
                description=operator.description
            )
            
            logger.info(
                f"ParseStrategyOperatorUseCase.execute - "
                f"成功解析運算子 operator_str={input_dto.operator_str} code={operator.code}"
            )
            
            return ParseStrategyOperatorOutputDTO(operator=operator_dto)
            
        except InvalidOperatorError as e:
            logger.error(f"ParseStrategyOperatorUseCase.execute - InvalidOperatorError: {str(e)}")
            raise StrategyOperatorParsingError(f"運算子解析失敗: {str(e)}")
        except StrategyOperatorParsingError:
            raise
        except Exception as e:
            logger.error(f"ParseStrategyOperatorUseCase.execute - 未預期的錯誤: {str(e)}")
            raise StrategyOperatorParsingError(f"解析運算子失敗: {str(e)}")


