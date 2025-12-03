"""
delete_user_stock_pool_use_case.py - 刪除使用者股票池 Use Case
實作刪除使用者股票池的業務邏輯
"""

from src.contexts.stock_pool.app.dtos.delete_user_stock_pool_dto import (
    DeleteUserStockPoolInputDTO,
    DeleteUserStockPoolOutputDTO
)
from src.contexts.stock_pool.app.errors import StockPoolNotFoundError, StockPoolValidationError
from src.contexts.stock_pool.domain.repositories.user_stock_pool_repository import UserStockPoolRepository
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class DeleteUserStockPoolUseCase:
    """
    刪除使用者股票池 Use Case
    
    流程：
    1. 查詢池是否存在
    2. 從 UserStockPoolRepository 中刪除該池
    3. 回傳刪除結果
    
    錯誤：
    - StockPoolNotFoundError: 股票池不存在
    - StockPoolValidationError: 使用者 ID 不匹配
    """
    
    def __init__(self, user_stock_pool_repository: UserStockPoolRepository):
        """
        初始化 DeleteUserStockPoolUseCase
        
        Args:
            user_stock_pool_repository: 使用者股票池儲存庫
        """
        self.user_stock_pool_repository = user_stock_pool_repository
    
    @handle_app_errors
    def execute(self, input_dto: DeleteUserStockPoolInputDTO) -> DeleteUserStockPoolOutputDTO:
        """
        執行刪除使用者股票池流程
        
        Args:
            input_dto: 刪除使用者股票池輸入 DTO
            
        Returns:
            DeleteUserStockPoolOutputDTO: 刪除使用者股票池輸出 DTO
            
        Raises:
            StockPoolNotFoundError: 股票池不存在
            StockPoolValidationError: 使用者 ID 不匹配
        """
        logger.info(f"DeleteUserStockPoolUseCase.execute - 開始刪除使用者股票池 pool_id={input_dto.pool_id}")
        
        try:
            # 查詢池是否存在
            pool = self.user_stock_pool_repository.find_by_id(input_dto.pool_id)
            
            # 若不存在則丟出錯誤
            if pool is None:
                logger.warn(f"DeleteUserStockPoolUseCase.execute - 找不到使用者股票池 pool_id={input_dto.pool_id}")
                raise StockPoolNotFoundError(f"找不到使用者股票池: {input_dto.pool_id}")
            
            # 驗證使用者 ID 是否匹配
            if pool.user_id != input_dto.user_id:
                logger.warn(f"DeleteUserStockPoolUseCase.execute - 使用者 ID 不匹配 pool_id={input_dto.pool_id} expected_user_id={pool.user_id} actual_user_id={input_dto.user_id}")
                raise StockPoolValidationError(f"使用者 ID 不匹配: {input_dto.user_id}")
            
            # 從 UserStockPoolRepository 中刪除該池
            result = self.user_stock_pool_repository.delete(input_dto.pool_id)
            
            if not result:
                logger.warn(f"DeleteUserStockPoolUseCase.execute - 刪除失敗 pool_id={input_dto.pool_id}")
                raise StockPoolNotFoundError(f"刪除使用者股票池失敗: {input_dto.pool_id}")
            
            logger.info(f"DeleteUserStockPoolUseCase.execute - 成功刪除使用者股票池 pool_id={input_dto.pool_id}")
            
            # 回傳刪除結果
            return DeleteUserStockPoolOutputDTO(success=True)
            
        except StockPoolNotFoundError:
            # 重新拋出，不需要轉換
            raise
        except StockPoolValidationError:
            # 重新拋出，不需要轉換
            raise
        except Exception as e:
            logger.error(f"DeleteUserStockPoolUseCase.execute - 未預期的錯誤: {str(e)}")
            raise StockPoolNotFoundError(f"刪除使用者股票池失敗: {str(e)}")


