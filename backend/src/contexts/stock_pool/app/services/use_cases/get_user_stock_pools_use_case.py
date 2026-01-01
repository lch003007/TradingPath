"""
get_user_stock_pools_use_case.py - 取得使用者所有股票池 Use Case
實作取得使用者所有股票池的業務邏輯
"""

from src.contexts.stock_pool.app.dtos.get_user_stock_pools_dto import (
    GetUserStockPoolsOutputDTO,
    UserStockPoolItemDTO
)
from src.contexts.stock_pool.domain.repositories.user_stock_pool_repository import UserStockPoolRepository
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class GetUserStockPoolsUseCase:
    """
    取得使用者所有股票池 Use Case
    
    流程：
    1. 從 UserStockPoolRepository 讀取指定使用者的所有股票池
    2. 轉換為 DTO 列表（包含 pool_id, name, symbol_count, updated_at）
    3. 回傳結果
    
    錯誤：
    無（空列表也是有效結果）
    """
    
    def __init__(self, user_stock_pool_repository: UserStockPoolRepository):
        """
        初始化 GetUserStockPoolsUseCase
        
        Args:
            user_stock_pool_repository: 使用者股票池儲存庫
        """
        self.user_stock_pool_repository = user_stock_pool_repository
    
    @handle_app_errors
    def execute(self, user_id: int) -> GetUserStockPoolsOutputDTO:
        """
        執行取得使用者所有股票池流程
        
        Args:
            user_id: 使用者 ID
        
        Returns:
            GetUserStockPoolsOutputDTO: 取得使用者所有股票池輸出 DTO
        """
        logger.info(f"GetUserStockPoolsUseCase.execute - 開始取得使用者所有股票池 user_id={user_id}")
        
        try:
            # 從 UserStockPoolRepository 讀取指定使用者的所有股票池
            pools = self.user_stock_pool_repository.find_by_user_id(user_id)
            
            logger.info(f"GetUserStockPoolsUseCase.execute - 找到 {len(pools)} 個使用者股票池 user_id={user_id}")
            
            # 將 Domain Entity 列表轉換為 DTO 列表
            pool_dtos = [
                UserStockPoolItemDTO(
                    pool_id=pool.pool_id,
                    name=pool.name,
                    symbol_count=len(pool.symbols),
                    updated_at=pool.updated_at
                )
                for pool in pools
            ]
            
            # 回傳結果
            return GetUserStockPoolsOutputDTO(pools=pool_dtos)
            
        except Exception as e:
            logger.error(f"GetUserStockPoolsUseCase.execute - 未預期的錯誤: {str(e)}")
            raise

