"""
get_all_user_stock_pools_use_case.py - 取得使用者所有股票池 Use Case
實作取得使用者所有股票池的業務邏輯
"""

from src.contexts.stock_pool.app.dtos.get_all_user_stock_pools_dto import (
    GetAllUserStockPoolsOutputDTO,
    UserStockPoolItemDTO
)
from src.contexts.stock_pool.domain.repositories.user_stock_pool_repository import UserStockPoolRepository
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class GetAllUserStockPoolsUseCase:
    """
    取得使用者所有股票池 Use Case
    
    流程：
    1. 從 UserStockPoolRepository 根據 user_id 取得所有使用者股票池
    2. 轉換為輸出 DTO
    3. 返回結果
    
    錯誤：
    - 無特定錯誤（空列表也是有效結果）
    """
    
    def __init__(self, user_stock_pool_repository: UserStockPoolRepository):
        """
        初始化 GetAllUserStockPoolsUseCase
        
        Args:
            user_stock_pool_repository: 使用者股票池儲存庫
        """
        self.user_stock_pool_repository = user_stock_pool_repository
    
    @handle_app_errors
    def execute(self, user_id: int) -> GetAllUserStockPoolsOutputDTO:
        """
        執行取得使用者所有股票池流程
        
        Args:
            user_id: 使用者 ID
            
        Returns:
            GetAllUserStockPoolsOutputDTO: 取得使用者所有股票池輸出 DTO
        """
        logger.info(f"GetAllUserStockPoolsUseCase.execute - 開始取得使用者所有股票池 user_id={user_id}")
        
        try:
            # 從 Repository 根據 user_id 取得所有使用者股票池
            pools = self.user_stock_pool_repository.find_by_user_id(user_id)
            
            logger.info(f"GetAllUserStockPoolsUseCase.execute - 找到 {len(pools)} 個使用者股票池 user_id={user_id}")
            
            # 轉換為輸出 DTO
            pool_items = [
                UserStockPoolItemDTO(
                    pool_id=pool.pool_id,
                    name=pool.name,
                    updated_at=pool.updated_at
                )
                for pool in pools
            ]
            
            return GetAllUserStockPoolsOutputDTO(pools=pool_items)
            
        except Exception as e:
            logger.error(f"GetAllUserStockPoolsUseCase.execute - 取得使用者所有股票池失敗: {str(e)}")
            raise

