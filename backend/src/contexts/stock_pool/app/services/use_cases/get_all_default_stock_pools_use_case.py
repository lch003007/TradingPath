"""
get_all_default_stock_pools_use_case.py - 取得所有預設股票池 Use Case
實作取得所有預設股票池的業務邏輯
"""

from src.contexts.stock_pool.app.dtos.get_all_default_stock_pools_dto import (
    GetAllDefaultStockPoolsOutputDTO,
    DefaultStockPoolItemDTO
)
from src.contexts.stock_pool.domain.repositories.default_stock_pool_repository import DefaultStockPoolRepository
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class GetAllDefaultStockPoolsUseCase:
    """
    取得所有預設股票池 Use Case
    
    流程：
    1. 從 DefaultStockPoolRepository 取得所有預設股票池
    2. 轉換為輸出 DTO
    3. 返回結果
    
    錯誤：
    - 無特定錯誤（空列表也是有效結果）
    """
    
    def __init__(self, default_stock_pool_repository: DefaultStockPoolRepository):
        """
        初始化 GetAllDefaultStockPoolsUseCase
        
        Args:
            default_stock_pool_repository: 預設股票池儲存庫
        """
        self.default_stock_pool_repository = default_stock_pool_repository
    
    @handle_app_errors
    def execute(self) -> GetAllDefaultStockPoolsOutputDTO:
        """
        執行取得所有預設股票池流程
        
        Returns:
            GetAllDefaultStockPoolsOutputDTO: 取得所有預設股票池輸出 DTO
        """
        logger.info("GetAllDefaultStockPoolsUseCase.execute - 開始取得所有預設股票池")
        
        try:
            # 從 Repository 取得所有預設股票池
            pools = self.default_stock_pool_repository.find_all()
            
            logger.info(f"GetAllDefaultStockPoolsUseCase.execute - 找到 {len(pools)} 個預設股票池")
            
            # 轉換為輸出 DTO
            pool_items = [
                DefaultStockPoolItemDTO(
                    pool_id=pool.pool_id,
                    name=pool.name
                )
                for pool in pools
            ]
            
            return GetAllDefaultStockPoolsOutputDTO(pools=pool_items)
            
        except Exception as e:
            logger.error(f"GetAllDefaultStockPoolsUseCase.execute - 取得所有預設股票池失敗: {str(e)}")
            raise

