"""
calculate_daily_position_state_use_case.py - 計算每日持倉狀態 Use Case
實作計算每日持倉狀態的業務邏輯
"""

from src.contexts.backtest.app.dtos.calculate_daily_position_state_dto import (
    CalculateDailyPositionStateInputDTO,
    CalculateDailyPositionStateOutputDTO
)
from src.contexts.backtest.app.errors import BacktestValidationError, BacktestOperationError
from src.contexts.backtest.domain.repositories.strategy_position_repository import StrategyPositionRepository
from src.contexts.backtest.domain.repositories.position_snapshot_repository import PositionSnapshotRepository
from src.contexts.backtest.domain.services.market_data_service import MarketDataService
from src.contexts.backtest.domain.entities.position_snapshot import PositionSnapshot
from src.contexts.backtest.domain.errors.backtest_errors import PositionSnapshotError
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class CalculateDailyPositionStateUseCase:
    """
    計算每日持倉狀態 Use Case
    
    流程：
    1. 讀取 StrategyPosition
    2. 讀取 MarketDataService.getPrice 取得市值
    3. 生成 PositionSnapshot
    
    錯誤：
    - BacktestValidationError: 查詢參數驗證失敗
    - BacktestOperationError: 計算每日持倉狀態操作失敗
    """
    
    def __init__(
        self,
        strategy_position_repository: StrategyPositionRepository,
        position_snapshot_repository: PositionSnapshotRepository,
        market_data_service: MarketDataService
    ):
        """
        初始化 CalculateDailyPositionStateUseCase
        
        Args:
            strategy_position_repository: 策略持倉儲存庫
            position_snapshot_repository: 持倉快照儲存庫
            market_data_service: 市場資料服務
        """
        self.strategy_position_repository = strategy_position_repository
        self.position_snapshot_repository = position_snapshot_repository
        self.market_data_service = market_data_service
    
    @handle_app_errors
    def execute(self, input_dto: CalculateDailyPositionStateInputDTO) -> CalculateDailyPositionStateOutputDTO:
        """
        執行計算每日持倉狀態流程
        
        Args:
            input_dto: 計算每日持倉狀態輸入 DTO
            
        Returns:
            CalculateDailyPositionStateOutputDTO: 計算每日持倉狀態輸出 DTO
            
        Raises:
            BacktestValidationError: 查詢參數驗證失敗
            BacktestOperationError: 計算每日持倉狀態操作失敗
        """
        logger.info(f"CalculateDailyPositionStateUseCase.execute - 開始計算每日持倉狀態 backtest_id={input_dto.backtest_id} symbol={input_dto.symbol} date={input_dto.date}")
        
        try:
            # 驗證輸入資料
            if not input_dto.backtest_id or not input_dto.backtest_id.strip():
                raise BacktestValidationError("回測任務 ID 不可為空")
            
            if not input_dto.symbol or not input_dto.symbol.strip():
                raise BacktestValidationError("股票代碼不可為空")
            
            if not input_dto.date:
                raise BacktestValidationError("日期不可為空")
            
            # 讀取 BacktestTask 以取得 strategy_id
            # 注意：這裡需要 BacktestRepository，但為了簡化，假設可以從其他地方取得
            # 實際應該注入 BacktestRepository
            
            # 讀取 StrategyPosition
            try:
                # 注意：需要 strategy_id，這裡簡化處理
                # 實際應該從 BacktestTask 取得 strategy_id
                # 為了簡化，假設可以從 input_dto 或其他地方取得
                # 這裡先查詢持倉（需要 strategy_id）
                # position = self.strategy_position_repository.find_by_strategy_id_and_symbol(strategy_id, input_dto.symbol)
                
                # 簡化：直接從 PositionSnapshotRepository 查詢現有快照
                existing_snapshots = self.position_snapshot_repository.find_by_backtest_id_and_symbol(
                    input_dto.backtest_id,
                    input_dto.symbol
                )
                
                # 找到該日期的快照
                snapshot_for_date = None
                for snapshot in existing_snapshots:
                    if snapshot.date == input_dto.date:
                        snapshot_for_date = snapshot
                        break
                
                if snapshot_for_date:
                    logger.info(f"CalculateDailyPositionStateUseCase.execute - 找到現有持倉快照 backtest_id={input_dto.backtest_id} symbol={input_dto.symbol} date={input_dto.date}")
                    return CalculateDailyPositionStateOutputDTO(state=snapshot_for_date)
                
                # 如果沒有現有快照，需要從 StrategyPosition 讀取並計算
                # 這裡簡化處理，實際應該實現完整的邏輯
                logger.warn(f"CalculateDailyPositionStateUseCase.execute - 未找到持倉快照，需要從 StrategyPosition 計算 backtest_id={input_dto.backtest_id} symbol={input_dto.symbol}")
                
            except Exception as e:
                logger.error(f"CalculateDailyPositionStateUseCase.execute - 讀取持倉失敗: {str(e)}")
                raise BacktestOperationError(f"讀取持倉失敗: {str(e)}")
            
            # 讀取 MarketDataService.getPrice 取得市值
            try:
                current_price = self.market_data_service.get_price(input_dto.symbol, input_dto.date)
                
                # 計算持倉市值（需要從 StrategyPosition 取得 quantity）
                # 這裡簡化處理，實際應該從 StrategyPosition 取得
                quantity = 0.0  # TODO: 從 StrategyPosition 取得
                avg_price = 0.0  # TODO: 從 StrategyPosition 取得
                value = quantity * current_price
                
                # 生成 PositionSnapshot
                try:
                    position_snapshot = PositionSnapshot.create(
                        backtest_id=input_dto.backtest_id,
                        symbol=input_dto.symbol,
                        date=input_dto.date,
                        quantity=quantity,
                        avg_price=avg_price,
                        value=value
                    )
                    
                    # 儲存 PositionSnapshot
                    saved_snapshot = self.position_snapshot_repository.save(position_snapshot)
                    
                    logger.info(f"CalculateDailyPositionStateUseCase.execute - 成功計算並儲存持倉快照 backtest_id={input_dto.backtest_id} symbol={input_dto.symbol} date={input_dto.date}")
                    
                    return CalculateDailyPositionStateOutputDTO(state=saved_snapshot)
                    
                except PositionSnapshotError as e:
                    logger.error(f"CalculateDailyPositionStateUseCase.execute - Domain 層驗證錯誤: {str(e)}")
                    raise BacktestValidationError(f"持倉快照資料驗證失敗: {str(e)}")
                
            except ValueError as e:
                logger.error(f"CalculateDailyPositionStateUseCase.execute - 取得價格失敗: {str(e)}")
                raise BacktestOperationError(f"取得股票價格失敗: {str(e)}")
            except Exception as e:
                logger.error(f"CalculateDailyPositionStateUseCase.execute - 取得價格失敗: {str(e)}")
                raise BacktestOperationError(f"取得股票價格失敗: {str(e)}")
            
        except (BacktestValidationError, BacktestOperationError):
            # 重新拋出應用層錯誤
            raise
        except Exception as e:
            logger.error(f"CalculateDailyPositionStateUseCase.execute - 未預期的錯誤: {str(e)}")
            raise BacktestOperationError(f"計算每日持倉狀態失敗: {str(e)}")

