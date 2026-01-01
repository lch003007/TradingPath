"""
create_user_stock_pool_use_case.py - 建立使用者股票池 Use Case
實作建立使用者股票池的業務邏輯
"""

from src.contexts.stock_pool.app.dtos.create_user_stock_pool_dto import (
    CreateUserStockPoolInputDTO,
    CreateUserStockPoolOutputDTO
)
from src.contexts.stock_pool.app.errors import StockPoolValidationError
from src.contexts.stock_pool.domain.repositories.user_stock_pool_repository import UserStockPoolRepository
from src.contexts.stock_pool.domain.entities.user_stock_pool import UserStockPool
from src.contexts.stock_pool.domain.errors import InvalidStockPoolError
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class CreateUserStockPoolUseCase:
    """
    建立使用者股票池 Use Case
    
    流程：
    1. 驗證池名稱與 symbols 合法性
    2. 建立 UserStockPool entity
    3. 寫入 UserStockPoolRepository
    4. 回傳建立結果
    
    錯誤：
    - StockPoolValidationError: 股票池資料驗證失敗
    """
    
    def __init__(self, user_stock_pool_repository: UserStockPoolRepository):
        """
        初始化 CreateUserStockPoolUseCase
        
        Args:
            user_stock_pool_repository: 使用者股票池儲存庫
        """
        self.user_stock_pool_repository = user_stock_pool_repository
    
    @handle_app_errors
    def execute(self, input_dto: CreateUserStockPoolInputDTO, user_id: int) -> CreateUserStockPoolOutputDTO:
        """
        執行建立使用者股票池流程
        
        Args:
            input_dto: 建立使用者股票池輸入 DTO
            user_id: 使用者 ID（從 JWT token 提取）
            
        Returns:
            CreateUserStockPoolOutputDTO: 建立使用者股票池輸出 DTO
            
        Raises:
            StockPoolValidationError: 股票池資料驗證失敗
        """
        logger.info(f"CreateUserStockPoolUseCase.execute - 開始建立使用者股票池 user_id={user_id} name={input_dto.name}")
        
        try:
            # 驗證池名稱與 symbols 合法性（由 Domain 層處理）
            # 建立 UserStockPool entity
            pool = UserStockPool.create(
                user_id=user_id,
                name=input_dto.name,
                symbols=input_dto.symbols if input_dto.symbols else []
            )
            
            logger.info(f"CreateUserStockPoolUseCase.execute - 已建立 UserStockPool entity pool_id={pool.pool_id}")
            
            # 寫入 UserStockPoolRepository
            saved_pool = self.user_stock_pool_repository.save(pool)
            
            logger.info(f"CreateUserStockPoolUseCase.execute - 成功建立使用者股票池 pool_id={saved_pool.pool_id}")
            
            # 回傳建立結果
            return CreateUserStockPoolOutputDTO(
                pool_id=saved_pool.pool_id,
                success=True
            )
            
        except InvalidStockPoolError as e:
            logger.error(f"CreateUserStockPoolUseCase.execute - Domain 層驗證錯誤: {str(e)}")
            raise StockPoolValidationError(f"股票池資料驗證失敗: {str(e)}")
        except Exception as e:
            logger.error(f"CreateUserStockPoolUseCase.execute - 未預期的錯誤: {str(e)}")
            raise StockPoolValidationError(f"建立使用者股票池失敗: {str(e)}")


