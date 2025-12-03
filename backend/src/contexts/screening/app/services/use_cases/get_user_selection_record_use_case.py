"""
get_user_selection_record_use_case.py - 取得使用者選股記錄 Use Case
實作取得使用者選股記錄的業務邏輯
"""

from src.contexts.screening.app.dtos.get_user_selection_record_dto import (
    GetUserSelectionRecordInputDTO,
    GetUserSelectionRecordOutputDTO,
    StockSelectionRecordDTO
)
from src.contexts.screening.app.errors import ScreeningNotFoundError
from src.contexts.screening.domain.repositories.stock_selection_result_repository import StockSelectionResultRepository
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class GetUserSelectionRecordUseCase:
    """
    取得使用者選股記錄 Use Case
    
    流程：
    1. 依 selection_id 查詢 StockSelectionResult
    2. 回傳結果
    
    錯誤：
    - ScreeningNotFoundError: 選股記錄不存在
    """
    
    def __init__(self, stock_selection_result_repository: StockSelectionResultRepository):
        """
        初始化 GetUserSelectionRecordUseCase
        
        Args:
            stock_selection_result_repository: 選股結果儲存庫
        """
        self.stock_selection_result_repository = stock_selection_result_repository
    
    @handle_app_errors
    def execute(self, input_dto: GetUserSelectionRecordInputDTO) -> GetUserSelectionRecordOutputDTO:
        """
        執行取得使用者選股記錄流程
        
        Args:
            input_dto: 取得使用者選股記錄輸入 DTO
            
        Returns:
            GetUserSelectionRecordOutputDTO: 取得使用者選股記錄輸出 DTO
            
        Raises:
            ScreeningNotFoundError: 選股記錄不存在
        """
        logger.info(f"GetUserSelectionRecordUseCase.execute - 開始取得使用者選股記錄 selection_id={input_dto.selection_id}")
        
        try:
            # 依 selection_id 查詢 StockSelectionResult
            selection_result = self.stock_selection_result_repository.find_by_id(input_dto.selection_id)
            
            if selection_result is None:
                logger.warn(f"GetUserSelectionRecordUseCase.execute - 找不到選股記錄 selection_id={input_dto.selection_id}")
                raise ScreeningNotFoundError(f"找不到選股記錄: {input_dto.selection_id}")
            
            logger.info(f"GetUserSelectionRecordUseCase.execute - 成功取得使用者選股記錄 selection_id={selection_result.selection_id}")
            
            # 將 Domain Entity 轉換為 DTO
            record_dto = StockSelectionRecordDTO(
                selection_id=selection_result.selection_id,
                user_id=selection_result.user_id,
                type=str(selection_result.type),
                symbols=selection_result.symbols,
                generated_at=selection_result.generated_at
            )
            
            # 回傳結果
            return GetUserSelectionRecordOutputDTO(record=record_dto)
            
        except ScreeningNotFoundError:
            raise
        except Exception as e:
            logger.error(f"GetUserSelectionRecordUseCase.execute - 未預期的錯誤: {str(e)}")
            raise ScreeningNotFoundError(f"取得使用者選股記錄失敗: {str(e)}")


