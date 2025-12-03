"""
generate_selection_result_use_case.py - 生成選股結果 Use Case
實作生成選股結果的業務邏輯
"""

from src.contexts.screening.app.dtos.generate_selection_result_dto import (
    GenerateSelectionResultInputDTO,
    GenerateSelectionResultOutputDTO,
    StockSelectionResultDTO
)
from src.contexts.screening.app.errors import ScreeningValidationError
from src.contexts.screening.domain.entities.stock_selection_result import StockSelectionResult
from src.contexts.screening.domain.entities.value_objects.selection_type import SelectionType
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class GenerateSelectionResultUseCase:
    """
    生成選股結果 Use Case
    
    流程：
    1. 建立 StockSelectionResult
    2. 檢查 symbols 不可為空
    3. 回傳結果（不存庫）
    
    錯誤：
    - ScreeningValidationError: 選股結果資料驗證失敗
    """
    
    def __init__(self):
        """初始化 GenerateSelectionResultUseCase"""
        pass
    
    @handle_app_errors
    def execute(self, input_dto: GenerateSelectionResultInputDTO) -> GenerateSelectionResultOutputDTO:
        """
        執行生成選股結果流程
        
        Args:
            input_dto: 生成選股結果輸入 DTO
            
        Returns:
            GenerateSelectionResultOutputDTO: 生成選股結果輸出 DTO
            
        Raises:
            ScreeningValidationError: 選股結果資料驗證失敗
        """
        logger.info(f"GenerateSelectionResultUseCase.execute - 開始生成選股結果 user_id={input_dto.user_id} type={input_dto.type} symbols_count={len(input_dto.symbols)}")
        
        try:
            # 驗證輸入參數
            if not input_dto.user_id or not input_dto.user_id.strip():
                logger.warn("GenerateSelectionResultUseCase.execute - 使用者 ID 為空")
                raise ScreeningValidationError("使用者 ID 不能為空")
            
            if not input_dto.type or not input_dto.type.strip():
                logger.warn("GenerateSelectionResultUseCase.execute - 選股結果類型為空")
                raise ScreeningValidationError("選股結果類型不能為空")
            
            # 檢查 symbols 不可為空（由 Domain 層處理）
            if not input_dto.symbols or len(input_dto.symbols) == 0:
                logger.warn("GenerateSelectionResultUseCase.execute - 股票代碼列表為空")
                raise ScreeningValidationError("股票代碼列表不能為空（選股結果必須包含至少一個股票代碼）")
            
            # 建立 SelectionType 值物件
            try:
                selection_type = SelectionType.create(input_dto.type)
            except ValueError as e:
                logger.warn(f"GenerateSelectionResultUseCase.execute - 選股結果類型驗證失敗 type={input_dto.type} error={str(e)}")
                raise ScreeningValidationError(f"選股結果類型驗證失敗: {str(e)}")
            
            # 建立 StockSelectionResult（不存庫）
            selection_result = StockSelectionResult.create(
                user_id=input_dto.user_id,
                type=selection_type,
                symbols=input_dto.symbols
            )
            
            # 驗證不變條件
            selection_result.validate_invariant()
            
            logger.info(f"GenerateSelectionResultUseCase.execute - 成功生成選股結果 selection_id={selection_result.selection_id}")
            
            # 將 Domain Entity 轉換為 DTO
            result_dto = StockSelectionResultDTO(
                selection_id=selection_result.selection_id,
                user_id=selection_result.user_id,
                type=str(selection_result.type),
                symbols=selection_result.symbols,
                generated_at=selection_result.generated_at
            )
            
            # 回傳結果（不存庫）
            return GenerateSelectionResultOutputDTO(selection_result=result_dto)
            
        except ScreeningValidationError:
            raise
        except ValueError as e:
            logger.error(f"GenerateSelectionResultUseCase.execute - Domain 層驗證錯誤: {str(e)}")
            raise ScreeningValidationError(f"選股結果資料驗證失敗: {str(e)}")
        except Exception as e:
            logger.error(f"GenerateSelectionResultUseCase.execute - 未預期的錯誤: {str(e)}")
            raise ScreeningValidationError(f"生成選股結果失敗: {str(e)}")


