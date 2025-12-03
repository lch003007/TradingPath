"""
update_capital_pool_balance_use_case.py - 更新資金池餘額 Use Case
實作更新資金池餘額的業務邏輯
"""

from src.contexts.user_portfolio.app.dtos.update_capital_pool_balance_dto import (
    UpdateCapitalPoolBalanceInputDTO,
    UpdateCapitalPoolBalanceOutputDTO
)
from src.contexts.user_portfolio.app.errors import (
    UserPortfolioNotFoundError,
    UserPortfolioValidationError
)
from src.contexts.user_portfolio.domain.repositories.user_capital_pool_repository import UserCapitalPoolRepository
from src.contexts.user_portfolio.domain.errors import (
    UserCapitalPoolNotFoundError,
    InvalidCapitalOperationError
)
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class UpdateCapitalPoolBalanceUseCase:
    """
    更新資金池餘額 Use Case
    
    流程：
    1. 讀取 UserCapitalPool
    2. 依 adjust_amount 增減 availableCapital / totalCapital
    3. 檢查餘額不可負值
    4. 寫入 UserCapitalPoolRepository
    5. 回傳成功與最新餘額
    
    錯誤：
    - UserPortfolioNotFoundError: 資金池不存在
    - UserPortfolioValidationError: 餘額調整失敗或餘額為負值
    """
    
    def __init__(self, user_capital_pool_repository: UserCapitalPoolRepository):
        """
        初始化 UpdateCapitalPoolBalanceUseCase
        
        Args:
            user_capital_pool_repository: 使用者資金池儲存庫
        """
        self.user_capital_pool_repository = user_capital_pool_repository
    
    @handle_app_errors
    def execute(self, input_dto: UpdateCapitalPoolBalanceInputDTO) -> UpdateCapitalPoolBalanceOutputDTO:
        """
        執行更新資金池餘額流程
        
        Args:
            input_dto: 更新資金池餘額輸入 DTO
            
        Returns:
            UpdateCapitalPoolBalanceOutputDTO: 更新資金池餘額輸出 DTO
            
        Raises:
            UserPortfolioNotFoundError: 資金池不存在
            UserPortfolioValidationError: 餘額調整失敗或餘額為負值
        """
        logger.info(f"UpdateCapitalPoolBalanceUseCase.execute - 開始更新資金池餘額 pool_id={input_dto.pool_id} adjust_amount={input_dto.adjust_amount}")
        
        try:
            # 讀取 UserCapitalPool
            pool = self.user_capital_pool_repository.find_by_id(input_dto.pool_id)
            
            if pool is None:
                logger.warn(f"UpdateCapitalPoolBalanceUseCase.execute - 找不到資金池 pool_id={input_dto.pool_id}")
                raise UserPortfolioNotFoundError(f"找不到資金池: {input_dto.pool_id}")
            
            logger.info(f"UpdateCapitalPoolBalanceUseCase.execute - 找到資金池 pool_id={pool.pool_id} available_capital={pool.available_capital} total_capital={pool.total_capital}")
            
            # 依 adjust_amount 增減 availableCapital / totalCapital
            if input_dto.adjust_amount > 0:
                # 增加資金
                pool.add_capital(input_dto.adjust_amount)
                logger.info(f"UpdateCapitalPoolBalanceUseCase.execute - 增加資金 {input_dto.adjust_amount}")
            elif input_dto.adjust_amount < 0:
                # 減少資金（提取）
                withdraw_amount = abs(input_dto.adjust_amount)
                pool.withdraw_capital(withdraw_amount)
                logger.info(f"UpdateCapitalPoolBalanceUseCase.execute - 減少資金 {withdraw_amount}")
            else:
                # adjust_amount == 0，不需要調整
                logger.info(f"UpdateCapitalPoolBalanceUseCase.execute - 調整金額為 0，無需調整")
            
            # 檢查餘額不可負值（由 Domain 層的 withdraw_capital 方法處理）
            # 如果餘額為負值，會拋出 ValueError
            
            logger.info(f"UpdateCapitalPoolBalanceUseCase.execute - 更新後餘額 available_capital={pool.available_capital} total_capital={pool.total_capital}")
            
            # 寫入 UserCapitalPoolRepository
            saved_pool = self.user_capital_pool_repository.save(pool)
            
            logger.info(f"UpdateCapitalPoolBalanceUseCase.execute - 成功更新資金池餘額 pool_id={saved_pool.pool_id} available_capital={saved_pool.available_capital}")
            
            # 回傳成功與最新餘額
            return UpdateCapitalPoolBalanceOutputDTO(
                success=True,
                available_capital=saved_pool.available_capital
            )
            
        except UserCapitalPoolNotFoundError as e:
            logger.error(f"UpdateCapitalPoolBalanceUseCase.execute - Domain 層錯誤: {str(e)}")
            raise UserPortfolioNotFoundError(f"找不到資金池: {input_dto.pool_id}")
        except InvalidCapitalOperationError as e:
            logger.error(f"UpdateCapitalPoolBalanceUseCase.execute - Domain 層操作錯誤: {str(e)}")
            raise UserPortfolioValidationError(f"資金池操作失敗: {str(e)}")
        except ValueError as e:
            logger.error(f"UpdateCapitalPoolBalanceUseCase.execute - 資料驗證錯誤: {str(e)}")
            raise UserPortfolioValidationError(f"餘額調整失敗: {str(e)}")
        except Exception as e:
            logger.error(f"UpdateCapitalPoolBalanceUseCase.execute - 未預期的錯誤: {str(e)}")
            raise UserPortfolioValidationError(f"更新資金池餘額失敗: {str(e)}")








