"""
save_user_selection_record_use_case.py - 儲存使用者選股記錄 Use Case
實作儲存使用者選股記錄的業務邏輯
"""

from src.contexts.screening.app.dtos.save_user_selection_record_dto import (
    SaveUserSelectionRecordInputDTO,
    SaveUserSelectionRecordOutputDTO
)
from src.contexts.screening.app.errors import ScreeningOperationError, ScreeningValidationError
from src.contexts.screening.domain.repositories.stock_selection_result_repository import StockSelectionResultRepository
from src.contexts.screening.domain.entities.stock_selection_result import StockSelectionResult
from src.contexts.screening.domain.entities.value_objects.selection_type import SelectionType
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class SaveUserSelectionRecordUseCase:
    """
    儲存使用者選股記錄 Use Case
    
    流程：
    1. 驗證 selection_id 與 symbols
    2. 寫入 StockSelectionResultRepository
    
    錯誤：
    - ScreeningValidationError: 選股記錄資料驗證失敗
    - ScreeningOperationError: 儲存選股記錄操作失敗
    """
    
    def __init__(self, stock_selection_result_repository: StockSelectionResultRepository):
        """
        初始化 SaveUserSelectionRecordUseCase
        
        Args:
            stock_selection_result_repository: 選股結果儲存庫
        """
        self.stock_selection_result_repository = stock_selection_result_repository
    
    @handle_app_errors
    def execute(self, input_dto: SaveUserSelectionRecordInputDTO) -> SaveUserSelectionRecordOutputDTO:
        """
        執行儲存使用者選股記錄流程
        
        Args:
            input_dto: 儲存使用者選股記錄輸入 DTO
            
        Returns:
            SaveUserSelectionRecordOutputDTO: 儲存使用者選股記錄輸出 DTO
            
        Raises:
            ScreeningValidationError: 選股記錄資料驗證失敗
            ScreeningOperationError: 儲存選股記錄操作失敗
        """
        logger.info(f"SaveUserSelectionRecordUseCase.execute - 開始儲存使用者選股記錄 selection_id={input_dto.selection_id} user_id={input_dto.user_id} type={input_dto.type}")
        
        try:
            # 驗證 selection_id
            if not input_dto.selection_id or not input_dto.selection_id.strip():
                logger.warn("SaveUserSelectionRecordUseCase.execute - 選股結果 ID 為空")
                raise ScreeningValidationError("選股結果 ID 不能為空")
            
            # 驗證 user_id
            if not input_dto.user_id or not input_dto.user_id.strip():
                logger.warn("SaveUserSelectionRecordUseCase.execute - 使用者 ID 為空")
                raise ScreeningValidationError("使用者 ID 不能為空")
            
            # 驗證 type
            if not input_dto.type or not input_dto.type.strip():
                logger.warn("SaveUserSelectionRecordUseCase.execute - 選股結果類型為空")
                raise ScreeningValidationError("選股結果類型不能為空")
            
            # 驗證 symbols 不可為空
            if not input_dto.symbols or len(input_dto.symbols) == 0:
                logger.warn("SaveUserSelectionRecordUseCase.execute - 股票代碼列表為空")
                raise ScreeningValidationError("股票代碼列表不能為空（選股結果必須包含至少一個股票代碼）")
            
            # 建立 SelectionType 值物件
            try:
                selection_type = SelectionType.create(input_dto.type)
            except ValueError as e:
                logger.warn(f"SaveUserSelectionRecordUseCase.execute - 選股結果類型驗證失敗 type={input_dto.type} error={str(e)}")
                raise ScreeningValidationError(f"選股結果類型驗證失敗: {str(e)}")
            
            # 建立 StockSelectionResult 實體（使用提供的 selection_id）
            selection_result = StockSelectionResult.create(
                user_id=input_dto.user_id,
                type=selection_type,
                symbols=input_dto.symbols,
                selection_id=input_dto.selection_id
            )
            
            # 驗證不變條件
            selection_result.validate_invariant()
            
            # 寫入 StockSelectionResultRepository
            saved_result = self.stock_selection_result_repository.save(selection_result)
            
            logger.info(f"SaveUserSelectionRecordUseCase.execute - 成功儲存使用者選股記錄 selection_id={saved_result.selection_id}")
            
            # 回傳儲存結果
            return SaveUserSelectionRecordOutputDTO(success=True)
            
        except ScreeningValidationError:
            raise
        except ValueError as e:
            logger.error(f"SaveUserSelectionRecordUseCase.execute - Domain 層驗證錯誤: {str(e)}")
            raise ScreeningValidationError(f"選股記錄資料驗證失敗: {str(e)}")
        except Exception as e:
            logger.error(f"SaveUserSelectionRecordUseCase.execute - 未預期的錯誤: {str(e)}")
            raise ScreeningOperationError(f"儲存使用者選股記錄失敗: {str(e)}")


