"""
apply_user_stock_pool_use_case.py - 套用使用者股票池 Use Case
實作套用使用者股票池的業務邏輯
"""

from typing import List
from src.contexts.screening.app.dtos.apply_user_stock_pool_dto import (
    ApplyUserStockPoolInputDTO,
    ApplyUserStockPoolOutputDTO
)
from src.contexts.screening.app.errors import ScreeningOperationError, ScreeningValidationError, ScreeningNotFoundError
from src.contexts.screening.domain.services.user_stock_pool_service import UserStockPoolService
from src.contexts.screening.domain.entities.value_objects.user_stock_pool_application_policy import UserStockPoolApplicationPolicy
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class ApplyUserStockPoolUseCase:
    """
    套用使用者股票池 Use Case
    
    流程：
    1. 讀取 UserStockPoolService.getPool
    2. 依 policy.mode 產生新 symbols
    3. 回傳結果
    
    錯誤：
    - ScreeningNotFoundError: 使用者股票池不存在
    - ScreeningValidationError: 套用模式驗證失敗
    - ScreeningOperationError: 套用使用者股票池操作失敗
    """
    
    def __init__(self, user_stock_pool_service: UserStockPoolService):
        """
        初始化 ApplyUserStockPoolUseCase
        
        Args:
            user_stock_pool_service: 使用者股票池服務
        """
        self.user_stock_pool_service = user_stock_pool_service
    
    @handle_app_errors
    def execute(self, input_dto: ApplyUserStockPoolInputDTO) -> ApplyUserStockPoolOutputDTO:
        """
        執行套用使用者股票池流程
        
        Args:
            input_dto: 套用使用者股票池輸入 DTO
            
        Returns:
            ApplyUserStockPoolOutputDTO: 套用使用者股票池輸出 DTO
            
        Raises:
            ScreeningNotFoundError: 使用者股票池不存在
            ScreeningValidationError: 套用模式驗證失敗
            ScreeningOperationError: 套用使用者股票池操作失敗
        """
        logger.info(f"ApplyUserStockPoolUseCase.execute - 開始套用使用者股票池 user_id={input_dto.user_id} pool_id={input_dto.pool_id} mode={input_dto.mode}")
        
        try:
            # 驗證輸入參數
            if not input_dto.user_id or not input_dto.user_id.strip():
                logger.warn("ApplyUserStockPoolUseCase.execute - 使用者 ID 為空")
                raise ScreeningValidationError("使用者 ID 不能為空")
            
            if not input_dto.pool_id or not input_dto.pool_id.strip():
                logger.warn("ApplyUserStockPoolUseCase.execute - 股票池 ID 為空")
                raise ScreeningValidationError("股票池 ID 不能為空")
            
            if not input_dto.symbols:
                logger.warn("ApplyUserStockPoolUseCase.execute - 選股結果股票代碼列表為空")
                raise ScreeningValidationError("選股結果股票代碼列表不能為空")
            
            # 讀取 UserStockPoolService.getPool
            pool = self.user_stock_pool_service.get_pool(input_dto.pool_id)
            
            if pool is None:
                logger.warn(f"ApplyUserStockPoolUseCase.execute - 找不到使用者股票池 pool_id={input_dto.pool_id}")
                raise ScreeningNotFoundError(f"找不到使用者股票池: {input_dto.pool_id}")
            
            # 驗證使用者 ID 是否匹配
            if pool.user_id != input_dto.user_id:
                logger.warn(f"ApplyUserStockPoolUseCase.execute - 使用者 ID 不匹配 pool.user_id={pool.user_id} input.user_id={input_dto.user_id}")
                raise ScreeningValidationError("使用者 ID 不匹配")
            
            # 建立套用策略
            try:
                policy = UserStockPoolApplicationPolicy.create(mode=input_dto.mode)
            except ValueError as e:
                logger.warn(f"ApplyUserStockPoolUseCase.execute - 套用模式驗證失敗 mode={input_dto.mode} error={str(e)}")
                raise ScreeningValidationError(f"套用模式驗證失敗: {str(e)}")
            
            # 依 policy.mode 產生新 symbols
            result_symbols: List[str] = []
            if policy.is_intersection():
                # 交集模式：只保留同時在選股結果和股票池中的股票
                result_symbols = pool.apply_intersection(input_dto.symbols)
            elif policy.is_filter():
                # 過濾模式：只保留在股票池中的選股結果
                result_symbols = pool.apply_filter(input_dto.symbols)
            elif policy.is_priority():
                # 優先模式：優先使用股票池中的股票，如果股票池為空則使用選股結果
                result_symbols = pool.apply_priority(input_dto.symbols)
            else:
                logger.error(f"ApplyUserStockPoolUseCase.execute - 未知的套用模式 mode={input_dto.mode}")
                raise ScreeningValidationError(f"未知的套用模式: {input_dto.mode}")
            
            logger.info(f"ApplyUserStockPoolUseCase.execute - 成功套用使用者股票池，結果包含 {len(result_symbols)} 支股票")
            
            # 回傳結果
            return ApplyUserStockPoolOutputDTO(symbols=result_symbols)
            
        except (ScreeningNotFoundError, ScreeningValidationError):
            raise
        except Exception as e:
            logger.error(f"ApplyUserStockPoolUseCase.execute - 未預期的錯誤: {str(e)}")
            raise ScreeningOperationError(f"套用使用者股票池失敗: {str(e)}")


