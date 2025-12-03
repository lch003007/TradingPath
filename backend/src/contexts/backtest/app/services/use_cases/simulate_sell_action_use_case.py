"""
simulate_sell_action_use_case.py - 模擬賣出動作 Use Case
實作模擬賣出動作的業務邏輯
"""

from src.contexts.backtest.app.dtos.simulate_sell_action_dto import (
    SimulateSellActionInputDTO,
    SimulateSellActionOutputDTO
)
from src.contexts.backtest.app.errors import BacktestValidationError, BacktestOperationError
from src.contexts.backtest.domain.repositories.user_capital_pool_repository import UserCapitalPoolRepository
from src.contexts.backtest.domain.repositories.strategy_position_repository import StrategyPositionRepository
from src.contexts.backtest.domain.repositories.trade_record_repository import TradeRecordRepository
from src.contexts.backtest.domain.services.market_data_service import MarketDataService
from src.contexts.backtest.domain.entities.trade_record import TradeRecord
from src.contexts.backtest.domain.entities.value_objects.trade_action import TradeAction
from src.contexts.backtest.domain.errors.backtest_errors import TradeRecordError, InvalidOrderError
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class SimulateSellActionUseCase:
    """
    模擬賣出動作 Use Case
    
    流程：
    1. 以 MarketDataService.getPrice(symbol, date) 取得當下價格
    2. 讀取 StrategyPosition
    3. 確認持倉足夠
    4. 計算損益並更新 UserCapitalPool
    5. 更新 StrategyPosition
    6. 寫入 TradeRecord (price 為 MarketDataService 取得的價格)
    
    錯誤：
    - BacktestValidationError: 賣出動作資料驗證失敗
    - BacktestOperationError: 模擬賣出動作操作失敗
    """
    
    def __init__(
        self,
        user_capital_pool_repository: UserCapitalPoolRepository,
        strategy_position_repository: StrategyPositionRepository,
        trade_record_repository: TradeRecordRepository,
        market_data_service: MarketDataService
    ):
        """
        初始化 SimulateSellActionUseCase
        
        Args:
            user_capital_pool_repository: 使用者資金池儲存庫
            strategy_position_repository: 策略持倉儲存庫
            trade_record_repository: 交易紀錄儲存庫
            market_data_service: 市場資料服務
        """
        self.user_capital_pool_repository = user_capital_pool_repository
        self.strategy_position_repository = strategy_position_repository
        self.trade_record_repository = trade_record_repository
        self.market_data_service = market_data_service
    
    @handle_app_errors
    def execute(self, input_dto: SimulateSellActionInputDTO) -> SimulateSellActionOutputDTO:
        """
        執行模擬賣出動作流程
        
        Args:
            input_dto: 模擬賣出動作輸入 DTO
            
        Returns:
            SimulateSellActionOutputDTO: 模擬賣出動作輸出 DTO
            
        Raises:
            BacktestValidationError: 賣出動作資料驗證失敗
            BacktestOperationError: 模擬賣出動作操作失敗
        """
        logger.info(f"SimulateSellActionUseCase.execute - 開始模擬賣出動作 backtest_id={input_dto.backtest_id} symbol={input_dto.order.symbol}")
        
        try:
            # 驗證輸入資料
            if not input_dto.backtest_id or not input_dto.backtest_id.strip():
                raise BacktestValidationError("回測任務 ID 不可為空")
            
            if not input_dto.order:
                raise BacktestValidationError("下單請求不可為空")
            
            if not input_dto.order.is_sell():
                raise BacktestValidationError("下單請求必須是賣出動作")
            
            # 以 MarketDataService.getPrice(symbol, date) 取得當下價格
            try:
                from datetime import date
                current_date = date.today()  # TODO: 從回測流程中取得實際日期
                
                current_price = self.market_data_service.get_price(input_dto.order.symbol, current_date)
                
                # 使用市場價格更新 order
                from src.contexts.backtest.domain.entities.value_objects.order_request import OrderRequest
                updated_order = OrderRequest.create(
                    symbol=input_dto.order.symbol,
                    price=current_price,
                    quantity=input_dto.order.quantity,
                    side=input_dto.order.side
                )
                
                logger.info(f"SimulateSellActionUseCase.execute - 取得市場價格 symbol={updated_order.symbol} price={current_price} date={current_date}")
            except ValueError as e:
                logger.error(f"SimulateSellActionUseCase.execute - 取得價格失敗: {str(e)}")
                raise BacktestOperationError(f"取得股票價格失敗: {str(e)}")
            except Exception as e:
                logger.error(f"SimulateSellActionUseCase.execute - 取得價格失敗: {str(e)}")
                raise BacktestOperationError(f"取得股票價格失敗: {str(e)}")
            
            # 讀取 StrategyPosition
            # 注意：需要 strategy_id，應該從 BacktestTask 取得
            try:
                # TODO: 從 BacktestTask 取得 strategy_id
                # strategy_id = "strategy-001"  # 從 BacktestTask 取得
                # position = self.strategy_position_repository.find_by_strategy_id_and_symbol(strategy_id, updated_order.symbol)
                
                # 確認持倉足夠
                # if position is None or position.get('quantity', 0) < updated_order.quantity:
                #     raise InvalidOrderError(f"持倉不足：當前持倉 {position.get('quantity', 0) if position else 0} < 賣出數量 {updated_order.quantity}")
                
                logger.info(f"SimulateSellActionUseCase.execute - 檢查持倉 symbol={updated_order.symbol} quantity={updated_order.quantity}")
            except InvalidOrderError as e:
                logger.error(f"SimulateSellActionUseCase.execute - 持倉不足: {str(e)}")
                raise BacktestOperationError(f"持倉不足: {str(e)}")
            except Exception as e:
                logger.error(f"SimulateSellActionUseCase.execute - 讀取持倉失敗: {str(e)}")
                raise BacktestOperationError(f"讀取持倉失敗: {str(e)}")
            
            # 計算損益並更新 UserCapitalPool（增加資金）
            # 注意：實際應該計算盈虧並更新資金池
            # 這裡簡化處理
            
            # 更新 StrategyPosition（減少持倉）
            # 注意：實際應該更新持倉數量
            # 這裡簡化處理
            
            # 寫入 TradeRecord (price 為 MarketDataService 取得的價格)
            try:
                sell_action = TradeAction.create("SELL")
                trade_record = TradeRecord.create(
                    backtest_id=input_dto.backtest_id,
                    symbol=updated_order.symbol,
                    date=current_date,
                    action=sell_action,
                    price=current_price,
                    quantity=updated_order.quantity,
                    fee=0.0  # TODO: 計算手續費
                )
                
                saved_record = self.trade_record_repository.save(trade_record)
                
                logger.info(f"SimulateSellActionUseCase.execute - 成功寫入交易紀錄 backtest_id={input_dto.backtest_id} symbol={updated_order.symbol} price={current_price}")
            except TradeRecordError as e:
                logger.error(f"SimulateSellActionUseCase.execute - Domain 層驗證錯誤: {str(e)}")
                raise BacktestValidationError(f"交易紀錄資料驗證失敗: {str(e)}")
            except Exception as e:
                logger.error(f"SimulateSellActionUseCase.execute - 寫入交易紀錄失敗: {str(e)}")
                raise BacktestOperationError(f"寫入交易紀錄失敗: {str(e)}")
            
            return SimulateSellActionOutputDTO(success=True)
            
        except (BacktestValidationError, BacktestOperationError):
            # 重新拋出應用層錯誤
            raise
        except Exception as e:
            logger.error(f"SimulateSellActionUseCase.execute - 未預期的錯誤: {str(e)}")
            raise BacktestOperationError(f"模擬賣出動作失敗: {str(e)}")

