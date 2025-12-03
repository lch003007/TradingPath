"""
manage_strategy_position_use_case.py - 管理策略持倉 Use Case
實作管理策略持倉的業務邏輯
"""

from src.contexts.user_portfolio.app.dtos.manage_strategy_position_dto import (
    ManageStrategyPositionInputDTO,
    ManageStrategyPositionOutputDTO,
    StrategyPositionDTO
)
from src.contexts.user_portfolio.app.errors import UserPortfolioValidationError
from src.contexts.user_portfolio.domain.repositories.strategy_position_repository import StrategyPositionRepository
from src.contexts.user_portfolio.domain.entities.strategy_position import StrategyPosition
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class ManageStrategyPositionUseCase:
    """
    管理策略持倉 Use Case
    
    流程：
    1. 讀取現有 StrategyPosition（若不存在則建立）
    2. 更新 quantity、avgPrice
    3. 寫入 StrategyPositionRepository
    4. 回傳最新 Position
    
    錯誤：
    - UserPortfolioValidationError: 持倉資料驗證失敗
    """
    
    def __init__(self, strategy_position_repository: StrategyPositionRepository):
        """
        初始化 ManageStrategyPositionUseCase
        
        Args:
            strategy_position_repository: 策略持倉儲存庫
        """
        self.strategy_position_repository = strategy_position_repository
    
    @handle_app_errors
    def execute(self, input_dto: ManageStrategyPositionInputDTO) -> ManageStrategyPositionOutputDTO:
        """
        執行管理策略持倉流程
        
        Args:
            input_dto: 管理策略持倉輸入 DTO
            
        Returns:
            ManageStrategyPositionOutputDTO: 管理策略持倉輸出 DTO
            
        Raises:
            UserPortfolioValidationError: 持倉資料驗證失敗
        """
        logger.info(f"ManageStrategyPositionUseCase.execute - 開始管理策略持倉 strategy_id={input_dto.strategy_id} user_id={input_dto.user_id} symbol={input_dto.symbol}")
        
        try:
            # 讀取現有 StrategyPosition（若不存在則建立）
            if input_dto.position_id:
                # 如果提供了 position_id，嘗試查找現有持倉
                position = self.strategy_position_repository.find_by_id(input_dto.position_id)
                
                if position is None:
                    logger.warn(f"ManageStrategyPositionUseCase.execute - 找不到指定的持倉 position_id={input_dto.position_id}，將建立新持倉")
                    # 建立新持倉
                    position = StrategyPosition.create(
                        strategy_id=input_dto.strategy_id,
                        user_id=input_dto.user_id,
                        symbol=input_dto.symbol,
                        quantity=input_dto.quantity,
                        avg_price=input_dto.avg_price,
                        position_id=input_dto.position_id
                    )
                else:
                    # 驗證持倉是否屬於指定的策略和使用者
                    if position.strategy_id != input_dto.strategy_id or position.user_id != input_dto.user_id or position.symbol != input_dto.symbol:
                        logger.error(f"ManageStrategyPositionUseCase.execute - 持倉資訊不匹配 position_id={input_dto.position_id}")
                        raise UserPortfolioValidationError("持倉資訊不匹配，無法更新")
                    
                    # 更新 quantity、avgPrice
                    # 如果數量增加，使用 add_quantity 方法（會自動計算加權平均價格）
                    if input_dto.quantity > position.quantity:
                        additional_quantity = input_dto.quantity - position.quantity
                        position.add_quantity(additional_quantity, input_dto.avg_price)
                    elif input_dto.quantity < position.quantity:
                        # 如果數量減少，使用 reduce_quantity 方法
                        reduce_quantity = position.quantity - input_dto.quantity
                        position.reduce_quantity(reduce_quantity)
                    else:
                        # 數量相同，只更新價格（如果價格不同）
                        if input_dto.avg_price != position.avg_price:
                            position.update_price(input_dto.avg_price)
            else:
                # 如果沒有提供 position_id，嘗試根據 strategy_id、user_id、symbol 查找
                position = self.strategy_position_repository.find_by_strategy_and_symbol(
                    input_dto.strategy_id,
                    input_dto.symbol
                )
                
                if position is None:
                    # 建立新持倉
                    logger.info(f"ManageStrategyPositionUseCase.execute - 建立新持倉 strategy_id={input_dto.strategy_id} symbol={input_dto.symbol}")
                    position = StrategyPosition.create(
                        strategy_id=input_dto.strategy_id,
                        user_id=input_dto.user_id,
                        symbol=input_dto.symbol,
                        quantity=input_dto.quantity,
                        avg_price=input_dto.avg_price
                    )
                else:
                    # 驗證持倉是否屬於指定的使用者
                    if position.user_id != input_dto.user_id:
                        logger.error(f"ManageStrategyPositionUseCase.execute - 持倉使用者不匹配 user_id={input_dto.user_id}")
                        raise UserPortfolioValidationError("持倉使用者不匹配，無法更新")
                    
                    # 更新 quantity、avgPrice
                    if input_dto.quantity > position.quantity:
                        additional_quantity = input_dto.quantity - position.quantity
                        position.add_quantity(additional_quantity, input_dto.avg_price)
                    elif input_dto.quantity < position.quantity:
                        reduce_quantity = position.quantity - input_dto.quantity
                        position.reduce_quantity(reduce_quantity)
                    else:
                        if input_dto.avg_price != position.avg_price:
                            position.update_price(input_dto.avg_price)
            
            logger.info(f"ManageStrategyPositionUseCase.execute - 已更新持倉 position_id={position.position_id} quantity={position.quantity} avg_price={position.avg_price}")
            
            # 寫入 StrategyPositionRepository
            saved_position = self.strategy_position_repository.save(position)
            
            logger.info(f"ManageStrategyPositionUseCase.execute - 成功管理策略持倉 position_id={saved_position.position_id}")
            
            # 將 Domain Entity 轉換為 DTO
            position_dto = StrategyPositionDTO(
                position_id=saved_position.position_id,
                strategy_id=saved_position.strategy_id,
                user_id=saved_position.user_id,
                symbol=saved_position.symbol,
                quantity=saved_position.quantity,
                avg_price=saved_position.avg_price,
                updated_at=saved_position.updated_at
            )
            
            # 回傳最新 Position
            return ManageStrategyPositionOutputDTO(position=position_dto)
            
        except ValueError as e:
            logger.error(f"ManageStrategyPositionUseCase.execute - 資料驗證錯誤: {str(e)}")
            raise UserPortfolioValidationError(f"持倉資料驗證失敗: {str(e)}")
        except Exception as e:
            logger.error(f"ManageStrategyPositionUseCase.execute - 未預期的錯誤: {str(e)}")
            raise UserPortfolioValidationError(f"管理策略持倉失敗: {str(e)}")








