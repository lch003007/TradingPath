"""
update_user_stock_pool_use_case.py - 更新使用者股票池 Use Case
實作更新使用者股票池的業務邏輯
"""

from src.contexts.stock_pool.app.dtos.update_user_stock_pool_dto import (
    UpdateUserStockPoolInputDTO,
    UpdateUserStockPoolOutputDTO
)
from src.contexts.stock_pool.app.errors import StockPoolNotFoundError, StockPoolValidationError
from src.contexts.stock_pool.domain.repositories.user_stock_pool_repository import UserStockPoolRepository
from src.contexts.stock_pool.domain.errors import (
    StockPoolNotFoundError as DomainStockPoolNotFoundError,
    InvalidStockPoolError
)
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class UpdateUserStockPoolUseCase:
    """
    更新使用者股票池 Use Case
    
    流程：
    1. 讀取現有 UserStockPool
    2. 更新名稱或 symbols
    3. 寫入 UserStockPoolRepository
    4. 回傳更新後資料
    
    錯誤：
    - StockPoolNotFoundError: 股票池不存在
    - StockPoolValidationError: 股票池資料驗證失敗
    """
    
    def __init__(self, user_stock_pool_repository: UserStockPoolRepository):
        """
        初始化 UpdateUserStockPoolUseCase
        
        Args:
            user_stock_pool_repository: 使用者股票池儲存庫
        """
        self.user_stock_pool_repository = user_stock_pool_repository
    
    @handle_app_errors
    def execute(self, input_dto: UpdateUserStockPoolInputDTO) -> UpdateUserStockPoolOutputDTO:
        """
        執行更新使用者股票池流程
        
        Args:
            input_dto: 更新使用者股票池輸入 DTO
            
        Returns:
            UpdateUserStockPoolOutputDTO: 更新使用者股票池輸出 DTO
            
        Raises:
            StockPoolNotFoundError: 股票池不存在
            StockPoolValidationError: 股票池資料驗證失敗
        """
        logger.info(f"UpdateUserStockPoolUseCase.execute - 開始更新使用者股票池 pool_id={input_dto.pool_id}")
        
        try:
            # 讀取現有 UserStockPool
            pool = self.user_stock_pool_repository.find_by_id(input_dto.pool_id)
            
            # 若不存在則丟出錯誤
            if pool is None:
                logger.warn(f"UpdateUserStockPoolUseCase.execute - 找不到使用者股票池 pool_id={input_dto.pool_id}")
                raise StockPoolNotFoundError(f"找不到使用者股票池: {input_dto.pool_id}")
            
            # 驗證使用者 ID 是否匹配
            if pool.user_id != input_dto.user_id:
                logger.warn(f"UpdateUserStockPoolUseCase.execute - 使用者 ID 不匹配 pool_id={input_dto.pool_id} expected_user_id={pool.user_id} actual_user_id={input_dto.user_id}")
                raise StockPoolValidationError(f"使用者 ID 不匹配: {input_dto.user_id}")
            
            # 更新名稱或 symbols
            pool.update_name(input_dto.name)
            pool.update_symbols(input_dto.symbols)
            
            logger.info(f"UpdateUserStockPoolUseCase.execute - 已更新 UserStockPool entity pool_id={pool.pool_id}")
            
            # 寫入 UserStockPoolRepository
            saved_pool = self.user_stock_pool_repository.save(pool)
            
            logger.info(f"UpdateUserStockPoolUseCase.execute - 成功更新使用者股票池 pool_id={saved_pool.pool_id} updated_at={saved_pool.updated_at}")
            
            # 回傳更新後資料
            return UpdateUserStockPoolOutputDTO(
                success=True,
                updated_at=saved_pool.updated_at
            )
            
        except DomainStockPoolNotFoundError as e:
            logger.error(f"UpdateUserStockPoolUseCase.execute - Domain 層錯誤: {str(e)}")
            raise StockPoolNotFoundError(f"找不到使用者股票池: {input_dto.pool_id}")
        except InvalidStockPoolError as e:
            logger.error(f"UpdateUserStockPoolUseCase.execute - Domain 層驗證錯誤: {str(e)}")
            raise StockPoolValidationError(f"股票池資料驗證失敗: {str(e)}")
        except Exception as e:
            logger.error(f"UpdateUserStockPoolUseCase.execute - 未預期的錯誤: {str(e)}")
            raise StockPoolValidationError(f"更新使用者股票池失敗: {str(e)}")


