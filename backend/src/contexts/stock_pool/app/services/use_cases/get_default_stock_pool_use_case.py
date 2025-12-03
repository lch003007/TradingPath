"""
get_default_stock_pool_use_case.py - 取得預設股票池 Use Case
實作取得預設股票池的業務邏輯
"""

from src.contexts.stock_pool.app.dtos.get_default_stock_pool_dto import (
    GetDefaultStockPoolInputDTO,
    GetDefaultStockPoolOutputDTO,
    DefaultStockPoolDTO
)
from src.contexts.stock_pool.app.errors import StockPoolNotFoundError
from src.contexts.stock_pool.domain.repositories.default_stock_pool_repository import DefaultStockPoolRepository
from src.contexts.stock_pool.domain.errors import StockPoolNotFoundError as DomainStockPoolNotFoundError
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class GetDefaultStockPoolUseCase:
    """
    取得預設股票池 Use Case
    
    流程：
    1. 從 DefaultStockPoolRepository 讀取預設股票池
    2. 若不存在則丟出 StockPoolNotFound
    3. 回傳 DefaultStockPool
    
    錯誤：
    - StockPoolNotFoundError: 股票池不存在
    """
    
    def __init__(self, default_stock_pool_repository: DefaultStockPoolRepository):
        """
        初始化 GetDefaultStockPoolUseCase
        
        Args:
            default_stock_pool_repository: 預設股票池儲存庫
        """
        self.default_stock_pool_repository = default_stock_pool_repository
    
    @handle_app_errors
    def execute(self, input_dto: GetDefaultStockPoolInputDTO) -> GetDefaultStockPoolOutputDTO:
        """
        執行取得預設股票池流程
        
        Args:
            input_dto: 取得預設股票池輸入 DTO
            
        Returns:
            GetDefaultStockPoolOutputDTO: 取得預設股票池輸出 DTO
            
        Raises:
            StockPoolNotFoundError: 股票池不存在
        """
        logger.info(f"GetDefaultStockPoolUseCase.execute - 開始取得預設股票池 pool_id={input_dto.pool_id}")
        
        try:
            # 從 DefaultStockPoolRepository 讀取預設股票池
            pool = self.default_stock_pool_repository.find_by_id(input_dto.pool_id)
            
            # 若不存在則丟出 StockPoolNotFound
            if pool is None:
                logger.warn(f"GetDefaultStockPoolUseCase.execute - 找不到預設股票池 pool_id={input_dto.pool_id}")
                raise StockPoolNotFoundError(f"找不到預設股票池: {input_dto.pool_id}")
            
            logger.info(f"GetDefaultStockPoolUseCase.execute - 成功取得預設股票池 pool_id={input_dto.pool_id}")
            
            # 將 Domain Entity 轉換為 DTO
            pool_dto = DefaultStockPoolDTO(
                pool_id=pool.pool_id,
                name=pool.name,
                symbols=pool.symbols
            )
            
            # 回傳 DefaultStockPool DTO
            return GetDefaultStockPoolOutputDTO(pool=pool_dto)
            
        except DomainStockPoolNotFoundError as e:
            logger.error(f"GetDefaultStockPoolUseCase.execute - Domain 層錯誤: {str(e)}")
            raise StockPoolNotFoundError(f"找不到預設股票池: {input_dto.pool_id}")
        except Exception as e:
            logger.error(f"GetDefaultStockPoolUseCase.execute - 未預期的錯誤: {str(e)}")
            raise StockPoolNotFoundError(f"取得預設股票池失敗: {str(e)}")

