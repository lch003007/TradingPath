"""
get_user_selection_history_use_case.py - 取得使用者選股歷史 Use Case
實作取得使用者選股歷史的業務邏輯
"""

from src.contexts.screening.app.dtos.get_user_selection_history_dto import (
    GetUserSelectionHistoryInputDTO,
    GetUserSelectionHistoryOutputDTO,
    StockSelectionHistoryRecordDTO
)
from src.contexts.screening.app.errors import ScreeningNotFoundError
from src.contexts.screening.domain.repositories.stock_selection_result_repository import StockSelectionResultRepository
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class GetUserSelectionHistoryUseCase:
    """
    取得使用者選股歷史 Use Case
    
    流程：
    1. 依 user_id 查詢全部選股紀錄
    2. 依 generatedAt 排序（Repository 層已處理）
    3. 回傳紀錄列表
    
    錯誤：
    - ScreeningNotFoundError: 使用者不存在或無選股記錄
    """
    
    def __init__(self, stock_selection_result_repository: StockSelectionResultRepository):
        """
        初始化 GetUserSelectionHistoryUseCase
        
        Args:
            stock_selection_result_repository: 選股結果儲存庫
        """
        self.stock_selection_result_repository = stock_selection_result_repository
    
    @handle_app_errors
    def execute(self, input_dto: GetUserSelectionHistoryInputDTO) -> GetUserSelectionHistoryOutputDTO:
        """
        執行取得使用者選股歷史流程
        
        Args:
            input_dto: 取得使用者選股歷史輸入 DTO
            
        Returns:
            GetUserSelectionHistoryOutputDTO: 取得使用者選股歷史輸出 DTO
            
        Raises:
            ScreeningNotFoundError: 使用者不存在或無選股記錄
        """
        logger.info(f"GetUserSelectionHistoryUseCase.execute - 開始取得使用者選股歷史 user_id={input_dto.user_id}")
        
        try:
            # 驗證使用者 ID
            if not input_dto.user_id or not input_dto.user_id.strip():
                logger.warn("GetUserSelectionHistoryUseCase.execute - 使用者 ID 為空")
                raise ScreeningNotFoundError("使用者 ID 不能為空")
            
            # 依 user_id 查詢全部選股紀錄（Repository 層已按 generatedAt 倒序排序）
            selection_results = self.stock_selection_result_repository.find_by_user_id(input_dto.user_id)
            
            if not selection_results:
                logger.info(f"GetUserSelectionHistoryUseCase.execute - 使用者無選股記錄 user_id={input_dto.user_id}")
                # 返回空列表，不拋出錯誤
                return GetUserSelectionHistoryOutputDTO(records=[])
            
            logger.info(f"GetUserSelectionHistoryUseCase.execute - 成功取得使用者選股歷史，共 {len(selection_results)} 筆記錄")
            
            # 將 Domain Entity 列表轉換為 DTO 列表
            records_dto = [
                StockSelectionHistoryRecordDTO(
                    selection_id=result.selection_id,
                    user_id=result.user_id,
                    type=str(result.type),
                    symbols=result.symbols,
                    generated_at=result.generated_at
                )
                for result in selection_results
            ]
            
            # 回傳紀錄列表（已按生成時間倒序排序）
            return GetUserSelectionHistoryOutputDTO(records=records_dto)
            
        except ScreeningNotFoundError:
            raise
        except Exception as e:
            logger.error(f"GetUserSelectionHistoryUseCase.execute - 未預期的錯誤: {str(e)}")
            raise ScreeningNotFoundError(f"取得使用者選股歷史失敗: {str(e)}")


