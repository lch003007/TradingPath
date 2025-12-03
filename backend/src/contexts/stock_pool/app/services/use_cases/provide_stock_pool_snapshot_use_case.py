"""
provide_stock_pool_snapshot_use_case.py - 提供股票池快照 Use Case
實作提供股票池快照的業務邏輯
"""

from src.contexts.stock_pool.app.dtos.provide_stock_pool_snapshot_dto import (
    ProvideStockPoolSnapshotInputDTO,
    ProvideStockPoolSnapshotOutputDTO,
    StockPoolSnapshotDTO
)
from src.contexts.stock_pool.app.errors import StockPoolNotFoundError, StockPoolValidationError
from src.contexts.stock_pool.domain.repositories.default_stock_pool_repository import DefaultStockPoolRepository
from src.contexts.stock_pool.domain.repositories.user_stock_pool_repository import UserStockPoolRepository
from src.contexts.stock_pool.domain.entities.value_objects.stock_pool_snapshot import StockPoolSnapshot
from src.contexts.stock_pool.domain.errors import StockPoolNotFoundError as DomainStockPoolNotFoundError
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class ProvideStockPoolSnapshotUseCase:
    """
    提供股票池快照 Use Case
    
    流程：
    1. 讀取預設或使用者股票池
    2. 組裝 StockPoolSnapshot VO
    3. 回傳快照給外部模組（如回測、策略選股、監督）
    
    錯誤：
    - StockPoolNotFoundError: 股票池不存在
    - StockPoolValidationError: 股票池類型或參數驗證失敗
    """
    
    def __init__(
        self,
        default_stock_pool_repository: DefaultStockPoolRepository,
        user_stock_pool_repository: UserStockPoolRepository
    ):
        """
        初始化 ProvideStockPoolSnapshotUseCase
        
        Args:
            default_stock_pool_repository: 預設股票池儲存庫
            user_stock_pool_repository: 使用者股票池儲存庫
        """
        self.default_stock_pool_repository = default_stock_pool_repository
        self.user_stock_pool_repository = user_stock_pool_repository
    
    @handle_app_errors
    def execute(self, input_dto: ProvideStockPoolSnapshotInputDTO) -> ProvideStockPoolSnapshotOutputDTO:
        """
        執行提供股票池快照流程
        
        Args:
            input_dto: 提供股票池快照輸入 DTO
            
        Returns:
            ProvideStockPoolSnapshotOutputDTO: 提供股票池快照輸出 DTO
            
        Raises:
            StockPoolNotFoundError: 股票池不存在
            StockPoolValidationError: 股票池類型或參數驗證失敗
        """
        logger.info(f"ProvideStockPoolSnapshotUseCase.execute - 開始提供股票池快照 pool_id={input_dto.pool_id} type={input_dto.type}")
        
        try:
            # 驗證股票池類型
            if input_dto.type not in ["default", "user"]:
                logger.warn(f"ProvideStockPoolSnapshotUseCase.execute - 無效的股票池類型 type={input_dto.type}")
                raise StockPoolValidationError(f"無效的股票池類型: {input_dto.type}，必須是 'default' 或 'user'")
            
            # 驗證使用者 ID（當 type 為 "user" 時需要）
            if input_dto.type == "user" and not input_dto.user_id:
                logger.warn(f"ProvideStockPoolSnapshotUseCase.execute - 使用者股票池需要 user_id")
                raise StockPoolValidationError("使用者股票池需要提供 user_id")
            
            pool = None
            
            # 讀取預設或使用者股票池
            if input_dto.type == "default":
                pool = self.default_stock_pool_repository.find_by_id(input_dto.pool_id)
            elif input_dto.type == "user":
                pool = self.user_stock_pool_repository.find_by_id(input_dto.pool_id)
                
                # 驗證使用者 ID 是否匹配
                if pool and pool.user_id != input_dto.user_id:
                    logger.warn(f"ProvideStockPoolSnapshotUseCase.execute - 使用者 ID 不匹配 pool_id={input_dto.pool_id} expected_user_id={pool.user_id} actual_user_id={input_dto.user_id}")
                    raise StockPoolValidationError(f"使用者 ID 不匹配: {input_dto.user_id}")
            
            # 若不存在則丟出錯誤
            if pool is None:
                logger.warn(f"ProvideStockPoolSnapshotUseCase.execute - 找不到股票池 pool_id={input_dto.pool_id} type={input_dto.type}")
                raise StockPoolNotFoundError(f"找不到股票池: {input_dto.pool_id}")
            
            # 組裝 StockPoolSnapshot VO
            snapshot_vo = StockPoolSnapshot.create(
                pool_id=pool.pool_id,
                name=pool.name,
                symbols=pool.symbols
            )
            
            logger.info(f"ProvideStockPoolSnapshotUseCase.execute - 成功提供股票池快照 pool_id={input_dto.pool_id} symbol_count={snapshot_vo.get_symbol_count()}")
            
            # 將 Value Object 轉換為 DTO
            snapshot_dto = StockPoolSnapshotDTO(
                pool_id=snapshot_vo.pool_id,
                name=snapshot_vo.name,
                symbols=list(snapshot_vo.symbols),  # 將 Tuple 轉換為 List
                fetched_at=snapshot_vo.fetched_at
            )
            
            # 回傳快照給外部模組（如回測、策略選股、監督）
            return ProvideStockPoolSnapshotOutputDTO(snapshot=snapshot_dto)
            
        except DomainStockPoolNotFoundError as e:
            logger.error(f"ProvideStockPoolSnapshotUseCase.execute - Domain 層錯誤: {str(e)}")
            raise StockPoolNotFoundError(f"找不到股票池: {input_dto.pool_id}")
        except StockPoolNotFoundError:
            # 重新拋出，不需要轉換
            raise
        except StockPoolValidationError:
            # 重新拋出，不需要轉換
            raise
        except Exception as e:
            logger.error(f"ProvideStockPoolSnapshotUseCase.execute - 未預期的錯誤: {str(e)}")
            raise StockPoolNotFoundError(f"提供股票池快照失敗: {str(e)}")

