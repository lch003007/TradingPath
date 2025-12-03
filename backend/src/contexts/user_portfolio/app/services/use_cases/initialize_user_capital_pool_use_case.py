"""
initialize_user_capital_pool_use_case.py - 初始化使用者資金池 Use Case
實作初始化使用者資金池的業務邏輯
"""

from src.contexts.user_portfolio.app.dtos.initialize_user_capital_pool_dto import (
    InitializeUserCapitalPoolInputDTO,
    InitializeUserCapitalPoolOutputDTO
)
from src.contexts.user_portfolio.app.errors import UserPortfolioValidationError
from src.contexts.user_portfolio.domain.repositories.user_capital_pool_repository import UserCapitalPoolRepository
from src.contexts.user_portfolio.domain.entities.user_capital_pool import UserCapitalPool
from src.contexts.user_portfolio.domain.errors import InvalidCapitalOperationError
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class InitializeUserCapitalPoolUseCase:
    """
    初始化使用者資金池 Use Case
    
    流程：
    1. 接收 userId 與初始資金
    2. 建立 UserCapitalPool entity
    3. 寫入 UserCapitalPoolRepository
    4. 回傳 poolId
    
    錯誤：
    - UserPortfolioValidationError: 資金池資料驗證失敗
    """
    
    def __init__(self, user_capital_pool_repository: UserCapitalPoolRepository):
        """
        初始化 InitializeUserCapitalPoolUseCase
        
        Args:
            user_capital_pool_repository: 使用者資金池儲存庫
        """
        self.user_capital_pool_repository = user_capital_pool_repository
    
    @handle_app_errors
    def execute(self, input_dto: InitializeUserCapitalPoolInputDTO) -> InitializeUserCapitalPoolOutputDTO:
        """
        執行初始化使用者資金池流程
        
        Args:
            input_dto: 初始化使用者資金池輸入 DTO
            
        Returns:
            InitializeUserCapitalPoolOutputDTO: 初始化使用者資金池輸出 DTO
            
        Raises:
            UserPortfolioValidationError: 資金池資料驗證失敗
        """
        logger.info(f"InitializeUserCapitalPoolUseCase.execute - 開始初始化使用者資金池 user_id={input_dto.user_id} initial_capital={input_dto.initial_capital}")
        
        try:
            # 檢查使用者是否已有資金池
            existing_pool = self.user_capital_pool_repository.find_by_user_id(input_dto.user_id)
            if existing_pool is not None:
                logger.warn(f"InitializeUserCapitalPoolUseCase.execute - 使用者已有資金池 user_id={input_dto.user_id} pool_id={existing_pool.pool_id}")
                raise UserPortfolioValidationError(f"使用者 {input_dto.user_id} 已有資金池，無法重複初始化")
            
            # 建立 UserCapitalPool entity
            pool = UserCapitalPool.create(
                user_id=input_dto.user_id,
                total_capital=input_dto.initial_capital
            )
            
            logger.info(f"InitializeUserCapitalPoolUseCase.execute - 已建立 UserCapitalPool entity pool_id={pool.pool_id}")
            
            # 寫入 UserCapitalPoolRepository
            saved_pool = self.user_capital_pool_repository.save(pool)
            
            logger.info(f"InitializeUserCapitalPoolUseCase.execute - 成功初始化使用者資金池 pool_id={saved_pool.pool_id}")
            
            # 回傳 poolId
            return InitializeUserCapitalPoolOutputDTO(
                pool_id=saved_pool.pool_id,
                success=True
            )
            
        except InvalidCapitalOperationError as e:
            logger.error(f"InitializeUserCapitalPoolUseCase.execute - Domain 層驗證錯誤: {str(e)}")
            raise UserPortfolioValidationError(f"資金池資料驗證失敗: {str(e)}")
        except ValueError as e:
            logger.error(f"InitializeUserCapitalPoolUseCase.execute - 資料驗證錯誤: {str(e)}")
            raise UserPortfolioValidationError(f"資金池資料驗證失敗: {str(e)}")
        except Exception as e:
            logger.error(f"InitializeUserCapitalPoolUseCase.execute - 未預期的錯誤: {str(e)}")
            raise UserPortfolioValidationError(f"初始化使用者資金池失敗: {str(e)}")








