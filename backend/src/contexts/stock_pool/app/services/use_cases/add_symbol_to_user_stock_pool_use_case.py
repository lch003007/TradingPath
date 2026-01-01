"""
add_symbol_to_user_stock_pool_use_case.py - 新增 Symbol 到使用者股票池 Use Case
實作新增 Symbol 到使用者股票池的業務邏輯
"""

from src.contexts.stock_pool.app.dtos.add_symbol_to_user_stock_pool_dto import (
    AddSymbolToUserStockPoolInputDTO,
    AddSymbolToUserStockPoolOutputDTO
)
from src.contexts.stock_pool.app.errors import StockPoolNotFoundError, StockPoolValidationError
from src.contexts.stock_pool.domain.repositories.user_stock_pool_repository import UserStockPoolRepository
from src.contexts.stock_pool.domain.errors import (
    StockPoolNotFoundError as DomainStockPoolNotFoundError,
    InvalidStockPoolError
)
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class AddSymbolToUserStockPoolUseCase:
    """
    新增 Symbol 到使用者股票池 Use Case
    
    流程：
    1. 讀取現有 UserStockPool
    2. 驗證使用者 ID 是否匹配
    3. 使用 entity 的 add_symbol 方法新增 symbol
    4. 寫入 UserStockPoolRepository
    5. 回傳更新後的 symbols 列表
    
    錯誤：
    - StockPoolNotFoundError: 股票池不存在
    - StockPoolValidationError: 股票池資料驗證失敗或使用者 ID 不匹配
    """
    
    def __init__(self, user_stock_pool_repository: UserStockPoolRepository):
        """
        初始化 AddSymbolToUserStockPoolUseCase
        
        Args:
            user_stock_pool_repository: 使用者股票池儲存庫
        """
        self.user_stock_pool_repository = user_stock_pool_repository
    
    @handle_app_errors
    def execute(self, input_dto: AddSymbolToUserStockPoolInputDTO, user_id: int) -> AddSymbolToUserStockPoolOutputDTO:
        """
        執行新增 Symbol 到使用者股票池流程
        
        Args:
            input_dto: 新增 Symbol 到使用者股票池輸入 DTO
            user_id: 使用者 ID（從 JWT token 取得）
            
        Returns:
            AddSymbolToUserStockPoolOutputDTO: 新增 Symbol 到使用者股票池輸出 DTO
            
        Raises:
            StockPoolNotFoundError: 股票池不存在
            StockPoolValidationError: 股票池資料驗證失敗或使用者 ID 不匹配
        """
        logger.info(f"AddSymbolToUserStockPoolUseCase.execute - 開始新增 symbol 到使用者股票池 pool_id={input_dto.pool_id} symbol={input_dto.symbol} user_id={user_id}")
        
        try:
            # 讀取現有 UserStockPool
            pool = self.user_stock_pool_repository.find_by_id(input_dto.pool_id)
            
            # 若不存在則丟出錯誤
            if pool is None:
                logger.warn(f"AddSymbolToUserStockPoolUseCase.execute - 找不到使用者股票池 pool_id={input_dto.pool_id}")
                raise StockPoolNotFoundError(f"找不到使用者股票池: {input_dto.pool_id}")
            
            # 驗證使用者 ID 是否匹配
            if pool.user_id != user_id:
                logger.warn(f"AddSymbolToUserStockPoolUseCase.execute - 使用者 ID 不匹配 pool_id={input_dto.pool_id} expected_user_id={pool.user_id} actual_user_id={user_id}")
                raise StockPoolValidationError(f"使用者 ID 不匹配: {user_id}")
            
            # 使用 entity 的 add_symbol 方法新增 symbol
            pool.add_symbol(input_dto.symbol)
            
            logger.info(f"AddSymbolToUserStockPoolUseCase.execute - 已新增 symbol 到 UserStockPool entity pool_id={pool.pool_id} symbol={input_dto.symbol}")
            
            # 寫入 UserStockPoolRepository
            saved_pool = self.user_stock_pool_repository.save(pool)
            
            logger.info(f"AddSymbolToUserStockPoolUseCase.execute - 成功新增 symbol 到使用者股票池 pool_id={saved_pool.pool_id} symbol={input_dto.symbol}")
            
            # 回傳更新後的 symbols 列表
            return AddSymbolToUserStockPoolOutputDTO(
                pool_id=saved_pool.pool_id,
                success=True,
                symbols=saved_pool.symbols,
                updated_at=saved_pool.updated_at
            )
            
        except (ValueError, InvalidStockPoolError) as e:
            logger.warn(f"AddSymbolToUserStockPoolUseCase.execute - 驗證失敗: {str(e)}")
            raise StockPoolValidationError(f"股票池資料驗證失敗: {str(e)}")
        except DomainStockPoolNotFoundError as e:
            logger.error(f"AddSymbolToUserStockPoolUseCase.execute - Domain 層錯誤: {str(e)}")
            raise StockPoolNotFoundError(f"找不到使用者股票池: {input_dto.pool_id}")
        except Exception as e:
            logger.error(f"AddSymbolToUserStockPoolUseCase.execute - 未預期的錯誤: {str(e)}")
            raise StockPoolValidationError(f"新增 symbol 到使用者股票池失敗: {str(e)}")
