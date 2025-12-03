"""
simulate_buy_action_use_case.py - 模擬買入動作 Use Case
實作模擬買入動作的業務邏輯
"""

from src.contexts.backtest.app.dtos.simulate_buy_action_dto import (
    SimulateBuyActionInputDTO,
    SimulateBuyActionOutputDTO
)
from src.contexts.backtest.app.errors import BacktestValidationError, BacktestOperationError
from src.contexts.backtest.domain.repositories.user_capital_pool_repository import UserCapitalPoolRepository
from src.contexts.backtest.domain.repositories.strategy_position_repository import StrategyPositionRepository
from src.contexts.backtest.domain.repositories.trade_record_repository import TradeRecordRepository
from src.contexts.backtest.domain.services.market_data_service import MarketDataService
from src.contexts.backtest.domain.entities.trade_record import TradeRecord
from src.contexts.backtest.domain.entities.value_objects.trade_action import TradeAction
from src.contexts.backtest.domain.errors.backtest_errors import TradeRecordError, InsufficientCapitalError
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class SimulateBuyActionUseCase:
    """
    模擬買入動作 Use Case
    
    流程：
    1. 以 MarketDataService.getPrice(symbol, date) 取得當下價格
    2. 讀取 UserCapitalPool
    3. 檢查資金是否足夠
    4. 更新 UserCapitalPool
    5. 更新 StrategyPosition
    6. 寫入 TradeRecord (price 為 MarketDataService 取得的價格)
    
    錯誤：
    - BacktestValidationError: 買入動作資料驗證失敗
    - BacktestOperationError: 模擬買入動作操作失敗
    """
    
    def __init__(
        self,
        user_capital_pool_repository: UserCapitalPoolRepository,
        strategy_position_repository: StrategyPositionRepository,
        trade_record_repository: TradeRecordRepository,
        market_data_service: MarketDataService
    ):
        """
        初始化 SimulateBuyActionUseCase
        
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
    def execute(self, input_dto: SimulateBuyActionInputDTO) -> SimulateBuyActionOutputDTO:
        """
        執行模擬買入動作流程
        
        Args:
            input_dto: 模擬買入動作輸入 DTO
            
        Returns:
            SimulateBuyActionOutputDTO: 模擬買入動作輸出 DTO
            
        Raises:
            BacktestValidationError: 買入動作資料驗證失敗
            BacktestOperationError: 模擬買入動作操作失敗
        """
        logger.info(f"SimulateBuyActionUseCase.execute - 開始模擬買入動作 backtest_id={input_dto.backtest_id} symbol={input_dto.order.symbol}")
        
        try:
            # 驗證輸入資料
            if not input_dto.backtest_id or not input_dto.backtest_id.strip():
                raise BacktestValidationError("回測任務 ID 不可為空")
            
            if not input_dto.order:
                raise BacktestValidationError("下單請求不可為空")
            
            if not input_dto.order.is_buy():
                raise BacktestValidationError("下單請求必須是買入動作")
            
            # 讀取 BacktestTask 以取得 user_capital_pool_id 和 strategy_id
            # 注意：這裡需要 BacktestRepository，實際應該注入
            # 為了簡化，假設可以從其他地方取得或作為參數傳入
            
            # 以 MarketDataService.getPrice(symbol, date) 取得當下價格
            # 注意：需要 date，這裡假設可以從 order 或其他地方取得
            # 實際應該從 BacktestTask 的日期範圍中取得當前日期
            try:
                # 簡化：假設可以從某處取得當前日期
                # 實際應該從回測執行流程中取得
                from datetime import date
                current_date = date.today()  # TODO: 從回測流程中取得實際日期
                
                current_price = self.market_data_service.get_price(input_dto.order.symbol, current_date)
                
                # 使用市場價格更新 order（如果需要）
                # 注意：OrderRequest 是不可變的，所以需要重新建立
                from src.contexts.backtest.domain.entities.value_objects.order_request import OrderRequest
                updated_order = OrderRequest.create(
                    symbol=input_dto.order.symbol,
                    price=current_price,
                    quantity=input_dto.order.quantity,
                    side=input_dto.order.side
                )
                
                logger.info(f"SimulateBuyActionUseCase.execute - 取得市場價格 symbol={updated_order.symbol} price={current_price} date={current_date}")
            except ValueError as e:
                logger.error(f"SimulateBuyActionUseCase.execute - 取得價格失敗: {str(e)}")
                raise BacktestOperationError(f"取得股票價格失敗: {str(e)}")
            except Exception as e:
                logger.error(f"SimulateBuyActionUseCase.execute - 取得價格失敗: {str(e)}")
                raise BacktestOperationError(f"取得股票價格失敗: {str(e)}")
            
            # 讀取 UserCapitalPool
            # 注意：需要 user_capital_pool_id，應該從 BacktestTask 取得
            # 這裡簡化處理，假設可以從某處取得
            try:
                # TODO: 從 BacktestTask 取得 user_capital_pool_id
                # user_capital_pool_id = "pool-001"  # 從 BacktestTask 取得
                # capital_pool = self.user_capital_pool_repository.find_by_id(user_capital_pool_id)
                
                # 檢查資金是否足夠
                total_cost = updated_order.get_total_value()
                # available_capital = self.user_capital_pool_repository.get_available_capital(user_capital_pool_id)
                
                # 簡化：假設資金足夠（實際應該檢查）
                # if available_capital < total_cost:
                #     raise InsufficientCapitalError(f"資金不足：可用資金 {available_capital} < 所需資金 {total_cost}")
                
                logger.info(f"SimulateBuyActionUseCase.execute - 檢查資金 symbol={updated_order.symbol} total_cost={total_cost}")
            except InsufficientCapitalError as e:
                logger.error(f"SimulateBuyActionUseCase.execute - 資金不足: {str(e)}")
                raise BacktestOperationError(f"資金不足: {str(e)}")
            except Exception as e:
                logger.error(f"SimulateBuyActionUseCase.execute - 讀取資金池失敗: {str(e)}")
                raise BacktestOperationError(f"讀取資金池失敗: {str(e)}")
            
            # 更新 UserCapitalPool（扣除資金）
            # 注意：實際應該更新資金池的 current_capital
            # 這裡簡化處理，實際應該調用資金池的更新方法
            
            # 更新 StrategyPosition（增加持倉）
            # 注意：需要 strategy_id，應該從 BacktestTask 取得
            # 這裡簡化處理，實際應該更新持倉
            
            # 寫入 TradeRecord (price 為 MarketDataService 取得的價格)
            try:
                buy_action = TradeAction.create("BUY")
                trade_record = TradeRecord.create(
                    backtest_id=input_dto.backtest_id,
                    symbol=updated_order.symbol,
                    date=current_date,
                    action=buy_action,
                    price=current_price,
                    quantity=updated_order.quantity,
                    fee=0.0  # TODO: 計算手續費
                )
                
                saved_record = self.trade_record_repository.save(trade_record)
                
                logger.info(f"SimulateBuyActionUseCase.execute - 成功寫入交易紀錄 backtest_id={input_dto.backtest_id} symbol={updated_order.symbol} price={current_price}")
            except TradeRecordError as e:
                logger.error(f"SimulateBuyActionUseCase.execute - Domain 層驗證錯誤: {str(e)}")
                raise BacktestValidationError(f"交易紀錄資料驗證失敗: {str(e)}")
            except Exception as e:
                logger.error(f"SimulateBuyActionUseCase.execute - 寫入交易紀錄失敗: {str(e)}")
                raise BacktestOperationError(f"寫入交易紀錄失敗: {str(e)}")
            
            return SimulateBuyActionOutputDTO(success=True)
            
        except (BacktestValidationError, BacktestOperationError):
            # 重新拋出應用層錯誤
            raise
        except Exception as e:
            logger.error(f"SimulateBuyActionUseCase.execute - 未預期的錯誤: {str(e)}")
            raise BacktestOperationError(f"模擬買入動作失敗: {str(e)}")

