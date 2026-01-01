"""
get_default_stock_pools_use_case.py - 取得所有預設股票池 Use Case
實作取得所有預設股票池的業務邏輯
"""

from src.contexts.stock_pool.app.dtos.get_default_stock_pools_dto import GetDefaultStockPoolsOutputDTO
from src.contexts.stock_pool.app.dtos.get_default_stock_pool_dto import DefaultStockPoolDTO
from src.contexts.stock_pool.domain.repositories.default_stock_pool_repository import DefaultStockPoolRepository
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class GetDefaultStockPoolsUseCase:
    """
    取得所有預設股票池 Use Case
    
    流程：
    1. 從 DefaultStockPoolRepository 讀取所有預設股票池
    2. 轉換為 DTO 列表
    3. 回傳結果
    
    錯誤：
    無（空列表也是有效結果）
    """
    
    def __init__(self, default_stock_pool_repository: DefaultStockPoolRepository):
        """
        初始化 GetDefaultStockPoolsUseCase
        
        Args:
            default_stock_pool_repository: 預設股票池儲存庫
        """
        self.default_stock_pool_repository = default_stock_pool_repository
    
    @handle_app_errors
    def execute(self) -> GetDefaultStockPoolsOutputDTO:
        """
        執行取得所有預設股票池流程
        
        Returns:
            GetDefaultStockPoolsOutputDTO: 取得所有預設股票池輸出 DTO
        """
        logger.info("GetDefaultStockPoolsUseCase.execute - 開始取得所有預設股票池")
        
        try:
            # 從 DefaultStockPoolRepository 讀取所有預設股票池
            pools = self.default_stock_pool_repository.find_all()
            
            logger.info(f"GetDefaultStockPoolsUseCase.execute - 找到 {len(pools)} 個預設股票池")
            
            # 將 Domain Entity 列表轉換為 DTO 列表
            pool_dtos = [
                DefaultStockPoolDTO(
                    pool_id=pool.pool_id,
                    name=pool.name,
                    symbols=pool.symbols
                )
                for pool in pools
            ]
            
            # 回傳結果
            return GetDefaultStockPoolsOutputDTO(pools=pool_dtos)
            
        except Exception as e:
            logger.error(f"GetDefaultStockPoolsUseCase.execute - 未預期的錯誤: {str(e)}")
            raise

