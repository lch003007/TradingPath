"""
parse_strategy_operand_use_case.py - 解析策略運算元 Use Case
實作解析策略運算元的業務邏輯
"""

from src.contexts.strategy_language.app.dtos.parse_strategy_operand_dto import (
    ParseStrategyOperandInputDTO,
    ParseStrategyOperandOutputDTO,
    StrategyOperandDTO,
)
from src.contexts.strategy_language.app.errors import StrategyOperandParsingError
from src.contexts.strategy_language.domain.entities.value_objects.strategy_operand import (
    StrategyOperand,
    OperandType,
)
from src.contexts.strategy_language.domain.errors import OperandParsingError
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class ParseStrategyOperandUseCase:
    """
    解析策略運算元 Use Case
    
    流程：
    1. 判斷字串類型為 CONSTANT / INDICATOR / FIELD
    2. 建立 StrategyOperand
    3. 格式錯誤則拋出 OperandParsingError
    
    錯誤：
    - StrategyOperandParsingError: 運算元解析失敗
    """
    
    def __init__(self):
        """
        初始化 ParseStrategyOperandUseCase
        """
        pass
    
    def _detect_operand_type(self, operand_str: str) -> OperandType:
        """
        偵測運算元類型
        
        Args:
            operand_str: 運算元字串
            
        Returns:
            OperandType: 運算元類型
            
        Raises:
            StrategyOperandParsingError: 無法判斷類型
        """
        operand_str = operand_str.strip()
        
        # 判斷是否為常數（純數字）
        try:
            float(operand_str)
            return OperandType.CONSTANT
        except ValueError:
            pass
        
        # 判斷是否為指標（包含括號，例如 SMA(20), RSI(14)）
        if '(' in operand_str and ')' in operand_str:
            return OperandType.INDICATOR
        
        # 判斷是否為欄位（常見的市場資料欄位名稱）
        common_fields = ["open", "high", "low", "close", "volume", "adj_close"]
        if operand_str.lower() in common_fields:
            return OperandType.FIELD
        
        # 預設為欄位（如果無法判斷，假設是欄位名稱）
        return OperandType.FIELD
    
    @handle_app_errors
    def execute(self, input_dto: ParseStrategyOperandInputDTO) -> ParseStrategyOperandOutputDTO:
        """
        執行解析策略運算元流程
        
        Args:
            input_dto: 解析策略運算元輸入 DTO
            
        Returns:
            ParseStrategyOperandOutputDTO: 解析策略運算元輸出 DTO
            
        Raises:
            StrategyOperandParsingError: 運算元解析失敗
        """
        logger.info(
            f"ParseStrategyOperandUseCase.execute - "
            f"開始解析運算元 operand_str={input_dto.operand_str}"
        )
        
        try:
            # 1. 驗證輸入
            if not input_dto.operand_str or not input_dto.operand_str.strip():
                error_msg = "運算元字串不能為空"
                logger.error(f"ParseStrategyOperandUseCase.execute - {error_msg}")
                raise StrategyOperandParsingError(error_msg)
            
            # 2. 判斷字串類型
            operand_type = self._detect_operand_type(input_dto.operand_str)
            
            # 3. 建立 StrategyOperand 值物件
            try:
                operand = StrategyOperand(
                    type=operand_type,
                    value=input_dto.operand_str.strip()
                )
            except ValueError as e:
                logger.error(f"ParseStrategyOperandUseCase.execute - 建立 StrategyOperand 失敗: {str(e)}")
                raise StrategyOperandParsingError(f"建立運算元失敗: {str(e)}")
            
            # 4. 轉換為 DTO
            operand_dto = StrategyOperandDTO(
                type=operand.type.value,
                value=operand.value
            )
            
            logger.info(
                f"ParseStrategyOperandUseCase.execute - "
                f"成功解析運算元 operand_str={input_dto.operand_str} type={operand.type.value}"
            )
            
            return ParseStrategyOperandOutputDTO(operand=operand_dto)
            
        except OperandParsingError as e:
            logger.error(f"ParseStrategyOperandUseCase.execute - OperandParsingError: {str(e)}")
            raise StrategyOperandParsingError(f"運算元解析失敗: {str(e)}")
        except StrategyOperandParsingError:
            raise
        except Exception as e:
            logger.error(f"ParseStrategyOperandUseCase.execute - 未預期的錯誤: {str(e)}")
            raise StrategyOperandParsingError(f"解析運算元失敗: {str(e)}")


