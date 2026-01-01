"""
get_stock_pool_symbols_use_case.py - 取得股票池 Symbols Use Case
實作根據股票池 ID 取得股票池中所有 symbols 的業務邏輯
"""

from src.contexts.stock_pool.app.dtos.get_stock_pool_symbols_dto import (
    GetStockPoolSymbolsInputDTO,
    GetStockPoolSymbolsOutputDTO
)
from src.contexts.stock_pool.app.errors import StockPoolNotFoundError
from src.contexts.stock_pool.domain.repositories.default_stock_pool_repository import DefaultStockPoolRepository
from src.contexts.stock_pool.domain.repositories.user_stock_pool_repository import UserStockPoolRepository
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class GetStockPoolSymbolsUseCase:
    """
    取得股票池 Symbols Use Case
    
    流程：
    1. 根據 pool_type 決定從哪個 repository 讀取
    2. 如果是 'user' 類型，驗證 user_id 是否匹配
    3. 返回 symbols 列表
    
    錯誤：
    - StockPoolNotFoundError: 股票池不存在
    - StockPoolValidationError: 使用者 ID 不匹配（僅 user 類型）
    """
    
    def __init__(
        self,
        default_stock_pool_repository: DefaultStockPoolRepository,
        user_stock_pool_repository: UserStockPoolRepository
    ):
        """
        初始化 GetStockPoolSymbolsUseCase
        
        Args:
            default_stock_pool_repository: 預設股票池儲存庫
            user_stock_pool_repository: 使用者股票池儲存庫
        """
        self.default_stock_pool_repository = default_stock_pool_repository
        self.user_stock_pool_repository = user_stock_pool_repository
    
    @handle_app_errors
    def execute(
        self,
        input_dto: GetStockPoolSymbolsInputDTO,
        user_id: int = None
    ) -> GetStockPoolSymbolsOutputDTO:
        """
        執行取得股票池 Symbols 流程
        
        Args:
            input_dto: 取得股票池 Symbols 輸入 DTO
            user_id: 使用者 ID（當 pool_type 為 'user' 時必填，用於驗證權限）
        
        Returns:
            GetStockPoolSymbolsOutputDTO: 取得股票池 Symbols 輸出 DTO
            
        Raises:
            StockPoolNotFoundError: 股票池不存在
            StockPoolValidationError: 使用者 ID 不匹配（僅 user 類型）
        """
        logger.info(f"GetStockPoolSymbolsUseCase.execute - 開始取得股票池 symbols pool_id={input_dto.pool_id} pool_type={input_dto.pool_type}")
        
        try:
            if input_dto.pool_type == "default":
                # 從 DefaultStockPoolRepository 讀取
                pool = self.default_stock_pool_repository.find_by_id(input_dto.pool_id)
                
                if pool is None:
                    logger.warn(f"GetStockPoolSymbolsUseCase.execute - 找不到預設股票池 pool_id={input_dto.pool_id}")
                    raise StockPoolNotFoundError(f"找不到預設股票池: {input_dto.pool_id}")
                
                symbols = pool.symbols
                
            elif input_dto.pool_type == "user":
                # 從 UserStockPoolRepository 讀取
                pool = self.user_stock_pool_repository.find_by_id(input_dto.pool_id)
                
                if pool is None:
                    logger.warn(f"GetStockPoolSymbolsUseCase.execute - 找不到使用者股票池 pool_id={input_dto.pool_id}")
                    raise StockPoolNotFoundError(f"找不到使用者股票池: {input_dto.pool_id}")
                
                # 驗證使用者 ID（如果提供）
                if user_id is not None and pool.user_id != user_id:
                    from src.contexts.stock_pool.app.errors import StockPoolValidationError
                    logger.warn(f"GetStockPoolSymbolsUseCase.execute - 使用者 ID 不匹配 pool_id={input_dto.pool_id} expected_user_id={pool.user_id} actual_user_id={user_id}")
                    raise StockPoolValidationError(f"使用者 ID 不匹配: {user_id}")
                
                symbols = pool.symbols
                
            else:
                from src.contexts.stock_pool.app.errors import StockPoolValidationError
                raise StockPoolValidationError(f"不支援的股票池類型: {input_dto.pool_type}")
            
            logger.info(f"GetStockPoolSymbolsUseCase.execute - 成功取得股票池 symbols pool_id={input_dto.pool_id} pool_type={input_dto.pool_type} symbol_count={len(symbols)}")
            
            # 回傳結果
            return GetStockPoolSymbolsOutputDTO(
                pool_id=input_dto.pool_id,
                pool_type=input_dto.pool_type,
                symbols=symbols
            )
            
        except Exception as e:
            logger.error(f"GetStockPoolSymbolsUseCase.execute - 未預期的錯誤: {str(e)}")
            raise

