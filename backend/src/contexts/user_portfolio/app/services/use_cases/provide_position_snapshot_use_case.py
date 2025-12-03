"""
provide_position_snapshot_use_case.py - 提供持倉快照 Use Case
實作提供持倉快照的業務邏輯
"""

from src.contexts.user_portfolio.app.dtos.provide_position_snapshot_dto import (
    ProvidePositionSnapshotInputDTO,
    ProvidePositionSnapshotOutputDTO,
    PositionSnapshotDTO
)
from src.contexts.user_portfolio.app.errors import (
    UserPortfolioNotFoundError,
    UserPortfolioValidationError
)
from src.contexts.user_portfolio.domain.repositories.strategy_position_repository import StrategyPositionRepository
from src.contexts.user_portfolio.domain.entities.value_objects.position_snapshot import PositionSnapshot
from src.contexts.user_portfolio.domain.errors import PositionNotFoundError
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class ProvidePositionSnapshotUseCase:
    """
    提供持倉快照 Use Case
    
    流程：
    1. 讀取 StrategyPosition
    2. 讀取最新價格（由行情模組或 Market Data 提供）
    3. 計算持倉價值 value
    4. 回傳 PositionSnapshot
    
    錯誤：
    - UserPortfolioNotFoundError: 持倉不存在
    - UserPortfolioValidationError: 取得價格失敗
    """
    
    def __init__(
        self,
        strategy_position_repository: StrategyPositionRepository,
        market_data_service=None  # 可選的市場資料服務，用於取得最新價格
    ):
        """
        初始化 ProvidePositionSnapshotUseCase
        
        Args:
            strategy_position_repository: 策略持倉儲存庫
            market_data_service: 市場資料服務（可選，用於取得最新價格）
        """
        self.strategy_position_repository = strategy_position_repository
        self.market_data_service = market_data_service
    
    @handle_app_errors
    def execute(self, input_dto: ProvidePositionSnapshotInputDTO) -> ProvidePositionSnapshotOutputDTO:
        """
        執行提供持倉快照流程
        
        Args:
            input_dto: 提供持倉快照輸入 DTO
            
        Returns:
            ProvidePositionSnapshotOutputDTO: 提供持倉快照輸出 DTO
            
        Raises:
            UserPortfolioNotFoundError: 持倉不存在
            UserPortfolioValidationError: 取得價格失敗
        """
        logger.info(f"ProvidePositionSnapshotUseCase.execute - 開始提供持倉快照 strategy_id={input_dto.strategy_id} user_id={input_dto.user_id} symbol={input_dto.symbol}")
        
        try:
            # 讀取 StrategyPosition
            position = self.strategy_position_repository.find_by_strategy_and_symbol(
                input_dto.strategy_id,
                input_dto.symbol
            )
            
            if position is None:
                logger.warn(f"ProvidePositionSnapshotUseCase.execute - 找不到持倉 strategy_id={input_dto.strategy_id} symbol={input_dto.symbol}")
                raise UserPortfolioNotFoundError(f"找不到持倉: strategy_id={input_dto.strategy_id}, symbol={input_dto.symbol}")
            
            # 驗證持倉是否屬於指定的使用者
            if position.user_id != input_dto.user_id:
                logger.error(f"ProvidePositionSnapshotUseCase.execute - 持倉使用者不匹配 user_id={input_dto.user_id}")
                raise UserPortfolioNotFoundError(f"持倉不屬於使用者: {input_dto.user_id}")
            
            logger.info(f"ProvidePositionSnapshotUseCase.execute - 找到持倉 position_id={position.position_id} quantity={position.quantity} avg_price={position.avg_price}")
            
            # 讀取最新價格（由行情模組或 Market Data 提供）
            # 如果沒有提供 market_data_service，則使用平均價格作為當前價格
            current_price = position.avg_price
            
            if self.market_data_service is not None:
                try:
                    # 嘗試從市場資料服務取得最新價格
                    latest_price = self.market_data_service.get_field(input_dto.symbol, "close")
                    if latest_price is not None and latest_price > 0:
                        current_price = float(latest_price)
                        logger.info(f"ProvidePositionSnapshotUseCase.execute - 從市場資料服務取得最新價格 {current_price}")
                    else:
                        logger.warn(f"ProvidePositionSnapshotUseCase.execute - 無法從市場資料服務取得有效價格，使用平均價格 {current_price}")
                except Exception as e:
                    logger.warn(f"ProvidePositionSnapshotUseCase.execute - 取得市場價格失敗: {str(e)}，使用平均價格 {current_price}")
            else:
                logger.info(f"ProvidePositionSnapshotUseCase.execute - 未提供市場資料服務，使用平均價格 {current_price}")
            
            # 計算持倉價值 value（使用最新價格）
            position_value = position.quantity * current_price
            
            logger.info(f"ProvidePositionSnapshotUseCase.execute - 計算持倉價值 quantity={position.quantity} current_price={current_price} value={position_value}")
            
            # 建立 PositionSnapshot 值物件
            snapshot = PositionSnapshot.create(
                strategy_id=position.strategy_id,
                symbol=position.symbol,
                quantity=position.quantity,
                avg_price=position.avg_price,
                value=position_value
            )
            
            logger.info(f"ProvidePositionSnapshotUseCase.execute - 成功建立持倉快照 value={snapshot.value}")
            
            # 將 Domain Value Object 轉換為 DTO
            snapshot_dto = PositionSnapshotDTO(
                strategy_id=snapshot.strategy_id,
                symbol=snapshot.symbol,
                quantity=snapshot.quantity,
                avg_price=snapshot.avg_price,
                value=snapshot.value,
                fetched_at=snapshot.fetched_at
            )
            
            # 回傳 PositionSnapshot
            return ProvidePositionSnapshotOutputDTO(snapshot=snapshot_dto)
            
        except PositionNotFoundError as e:
            logger.error(f"ProvidePositionSnapshotUseCase.execute - Domain 層錯誤: {str(e)}")
            raise UserPortfolioNotFoundError(f"找不到持倉: strategy_id={input_dto.strategy_id}, symbol={input_dto.symbol}")
        except ValueError as e:
            logger.error(f"ProvidePositionSnapshotUseCase.execute - 資料驗證錯誤: {str(e)}")
            raise UserPortfolioValidationError(f"持倉快照建立失敗: {str(e)}")
        except Exception as e:
            logger.error(f"ProvidePositionSnapshotUseCase.execute - 未預期的錯誤: {str(e)}")
            raise UserPortfolioValidationError(f"提供持倉快照失敗: {str(e)}")








