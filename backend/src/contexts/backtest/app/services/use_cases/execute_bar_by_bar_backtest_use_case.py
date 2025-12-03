"""
execute_bar_by_bar_backtest_use_case.py - 執行逐K回測 Use Case
實作執行逐K回測的業務邏輯
"""

from datetime import date, timedelta
from typing import List, Optional
from src.contexts.backtest.app.dtos.execute_bar_by_bar_backtest_dto import (
    ExecuteBarByBarBacktestInputDTO,
    ExecuteBarByBarBacktestOutputDTO
)
from src.contexts.backtest.app.errors import BacktestValidationError, BacktestOperationError
from src.contexts.backtest.domain.repositories.backtest_repository import BacktestRepository
from src.contexts.backtest.domain.repositories.user_capital_pool_repository import UserCapitalPoolRepository
from src.contexts.backtest.domain.repositories.strategy_position_repository import StrategyPositionRepository
from src.contexts.backtest.domain.services.market_data_service import MarketDataService
from src.contexts.backtest.domain.services.strategy_language_service import StrategyLanguageService
from src.contexts.backtest.app.services.use_cases.simulate_buy_action_use_case import SimulateBuyActionUseCase
from src.contexts.backtest.app.services.use_cases.simulate_sell_action_use_case import SimulateSellActionUseCase
from src.contexts.backtest.app.services.use_cases.calculate_daily_position_state_use_case import CalculateDailyPositionStateUseCase
from src.contexts.backtest.app.services.use_cases.generate_equity_curve_use_case import GenerateEquityCurveUseCase
from src.contexts.backtest.app.services.use_cases.calculate_drawdown_and_win_rate_use_case import CalculateDrawdownAndWinRateUseCase
from src.contexts.backtest.app.services.use_cases.save_backtest_result_use_case import SaveBacktestResultUseCase
from src.contexts.backtest.domain.entities.value_objects.order_request import OrderRequest
from src.contexts.backtest.domain.entities.value_objects.trade_action import TradeAction
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class ExecuteBarByBarBacktestUseCase:
    """
    執行逐K回測 Use Case
    
    流程：
    1. 讀取 BacktestTask
    2. 依需求取得 symbols：可來自 MarketDataService.getUniverse() 或外部選股結果
    3. 初始化 UserCapitalPool 與 StrategyPosition
    4. 逐日對每個 symbol 呼叫 StrategyLanguageService.evaluate(strategyId, symbol, date)
    5. 若 evaluate 回傳 buy/sell 訊號 → 呼叫 SimulateBuyAction 或 SimulateSellAction
    6. 生成 PositionSnapshot
    7. 生成 EquityCurvePoint
    8. 計算 BacktestResult
    
    錯誤：
    - BacktestValidationError: 回測參數驗證失敗
    - BacktestOperationError: 執行逐K回測操作失敗
    """
    
    def __init__(
        self,
        backtest_repository: BacktestRepository,
        user_capital_pool_repository: UserCapitalPoolRepository,
        strategy_position_repository: StrategyPositionRepository,
        market_data_service: MarketDataService,
        strategy_language_service: StrategyLanguageService,
        simulate_buy_action_use_case: SimulateBuyActionUseCase,
        simulate_sell_action_use_case: SimulateSellActionUseCase,
        calculate_daily_position_state_use_case: CalculateDailyPositionStateUseCase,
        generate_equity_curve_use_case: GenerateEquityCurveUseCase,
        calculate_drawdown_and_win_rate_use_case: CalculateDrawdownAndWinRateUseCase,
        save_backtest_result_use_case: SaveBacktestResultUseCase
    ):
        """
        初始化 ExecuteBarByBarBacktestUseCase
        
        Args:
            backtest_repository: 回測任務儲存庫
            user_capital_pool_repository: 使用者資金池儲存庫
            strategy_position_repository: 策略持倉儲存庫
            market_data_service: 市場資料服務
            strategy_language_service: 策略語言服務
            simulate_buy_action_use_case: 模擬買入動作用例
            simulate_sell_action_use_case: 模擬賣出動作用例
            calculate_daily_position_state_use_case: 計算每日持倉狀態用例
            generate_equity_curve_use_case: 生成資金曲線用例
            calculate_drawdown_and_win_rate_use_case: 計算回撤與勝率用例
            save_backtest_result_use_case: 儲存回測結果用例
        """
        self.backtest_repository = backtest_repository
        self.user_capital_pool_repository = user_capital_pool_repository
        self.strategy_position_repository = strategy_position_repository
        self.market_data_service = market_data_service
        self.strategy_language_service = strategy_language_service
        self.simulate_buy_action_use_case = simulate_buy_action_use_case
        self.simulate_sell_action_use_case = simulate_sell_action_use_case
        self.calculate_daily_position_state_use_case = calculate_daily_position_state_use_case
        self.generate_equity_curve_use_case = generate_equity_curve_use_case
        self.calculate_drawdown_and_win_rate_use_case = calculate_drawdown_and_win_rate_use_case
        self.save_backtest_result_use_case = save_backtest_result_use_case
    
    @handle_app_errors
    def execute(self, input_dto: ExecuteBarByBarBacktestInputDTO) -> ExecuteBarByBarBacktestOutputDTO:
        """
        執行逐K回測流程
        
        Args:
            input_dto: 執行逐K回測輸入 DTO
            
        Returns:
            ExecuteBarByBarBacktestOutputDTO: 執行逐K回測輸出 DTO
            
        Raises:
            BacktestValidationError: 回測參數驗證失敗
            BacktestOperationError: 執行逐K回測操作失敗
        """
        logger.info(f"ExecuteBarByBarBacktestUseCase.execute - 開始執行逐K回測 backtest_id={input_dto.backtest_id}")
        
        try:
            # 驗證輸入資料
            if not input_dto.backtest_id or not input_dto.backtest_id.strip():
                raise BacktestValidationError("回測任務 ID 不可為空")
            
            # 讀取 BacktestTask
            try:
                backtest_task = self.backtest_repository.find_by_id(input_dto.backtest_id)
                
                if backtest_task is None:
                    logger.error(f"ExecuteBarByBarBacktestUseCase.execute - 回測任務不存在 backtest_id={input_dto.backtest_id}")
                    raise BacktestOperationError(f"回測任務不存在: {input_dto.backtest_id}")
                
                logger.info(f"ExecuteBarByBarBacktestUseCase.execute - 成功讀取回測任務 backtest_id={backtest_task.backtest_id} strategy_id={backtest_task.strategy_id} start_date={backtest_task.start_date} end_date={backtest_task.end_date}")
            except BacktestOperationError:
                raise
            except Exception as e:
                logger.error(f"ExecuteBarByBarBacktestUseCase.execute - 讀取回測任務失敗: {str(e)}")
                raise BacktestOperationError(f"讀取回測任務失敗: {str(e)}")
            
            # 依需求取得 symbols：可來自 MarketDataService.getUniverse() 或外部選股結果
            try:
                symbols = self.market_data_service.get_universe()
                
                if not symbols:
                    logger.warn(f"ExecuteBarByBarBacktestUseCase.execute - 沒有可交易的股票列表")
                    return ExecuteBarByBarBacktestOutputDTO(success=False)
                
                logger.info(f"ExecuteBarByBarBacktestUseCase.execute - 取得股票列表 symbol_count={len(symbols)}")
            except Exception as e:
                logger.error(f"ExecuteBarByBarBacktestUseCase.execute - 取得股票列表失敗: {str(e)}")
                raise BacktestOperationError(f"取得股票列表失敗: {str(e)}")
            
            # 初始化 UserCapitalPool 與 StrategyPosition
            # 注意：實際應該初始化資金池和持倉狀態
            # 這裡簡化處理，假設已經初始化
            
            # 逐日對每個 symbol 呼叫 StrategyLanguageService.evaluate(strategyId, symbol, date)
            try:
                current_date = backtest_task.start_date
                end_date = backtest_task.end_date
                
                while current_date <= end_date:
                    logger.info(f"ExecuteBarByBarBacktestUseCase.execute - 處理日期 {current_date} backtest_id={backtest_task.backtest_id}")
                    
                    # 對每個 symbol 評估策略
                    for symbol in symbols:
                        try:
                            # 呼叫 StrategyLanguageService.evaluate(strategyId, symbol, date)
                            evaluation_result = self.strategy_language_service.evaluate(
                                strategy_id=backtest_task.strategy_id,
                                symbol=symbol,
                                date=current_date
                            )
                            
                            # 若 evaluate 回傳 buy/sell 訊號 → 呼叫 SimulateBuyAction 或 SimulateSellAction
                            signal = evaluation_result.get('signal')
                            
                            if signal == "BUY":
                                # 建立買入訂單（簡化：使用固定數量）
                                buy_action = TradeAction.create("BUY")
                                order = OrderRequest.create(
                                    symbol=symbol,
                                    price=0.0,  # 將由 MarketDataService 取得實際價格
                                    quantity=10.0,  # TODO: 從策略或配置中取得
                                    side=buy_action
                                )
                                
                                # 呼叫 SimulateBuyAction
                                from src.contexts.backtest.app.dtos.simulate_buy_action_dto import SimulateBuyActionInputDTO
                                buy_input = SimulateBuyActionInputDTO(
                                    backtest_id=backtest_task.backtest_id,
                                    order=order
                                )
                                self.simulate_buy_action_use_case.execute(buy_input)
                                
                                logger.info(f"ExecuteBarByBarBacktestUseCase.execute - 執行買入動作 symbol={symbol} date={current_date}")
                            
                            elif signal == "SELL":
                                # 建立賣出訂單
                                sell_action = TradeAction.create("SELL")
                                order = OrderRequest.create(
                                    symbol=symbol,
                                    price=0.0,  # 將由 MarketDataService 取得實際價格
                                    quantity=10.0,  # TODO: 從持倉中取得
                                    side=sell_action
                                )
                                
                                # 呼叫 SimulateSellAction
                                from src.contexts.backtest.app.dtos.simulate_sell_action_dto import SimulateSellActionInputDTO
                                sell_input = SimulateSellActionInputDTO(
                                    backtest_id=backtest_task.backtest_id,
                                    order=order
                                )
                                self.simulate_sell_action_use_case.execute(sell_input)
                                
                                logger.info(f"ExecuteBarByBarBacktestUseCase.execute - 執行賣出動作 symbol={symbol} date={current_date}")
                        
                        except Exception as e:
                            logger.warn(f"ExecuteBarByBarBacktestUseCase.execute - 處理 symbol={symbol} date={current_date} 失敗: {str(e)}")
                            # 繼續處理下一個 symbol
                            continue
                    
                    # 生成 PositionSnapshot（對每個有持倉的 symbol）
                    # 這裡簡化處理，實際應該對所有有持倉的 symbol 生成快照
                    
                    # 生成 EquityCurvePoint
                    # 這裡簡化處理，實際應該每日生成
                    
                    # 移到下一個交易日
                    current_date += timedelta(days=1)
                
                logger.info(f"ExecuteBarByBarBacktestUseCase.execute - 完成逐日處理 backtest_id={backtest_task.backtest_id}")
            except Exception as e:
                logger.error(f"ExecuteBarByBarBacktestUseCase.execute - 逐日處理失敗: {str(e)}")
                raise BacktestOperationError(f"逐日處理失敗: {str(e)}")
            
            # 生成 EquityCurve
            try:
                from src.contexts.backtest.app.dtos.generate_equity_curve_dto import GenerateEquityCurveInputDTO
                equity_input = GenerateEquityCurveInputDTO(backtest_id=backtest_task.backtest_id)
                self.generate_equity_curve_use_case.execute(equity_input)
                
                logger.info(f"ExecuteBarByBarBacktestUseCase.execute - 成功生成資金曲線 backtest_id={backtest_task.backtest_id}")
            except Exception as e:
                logger.error(f"ExecuteBarByBarBacktestUseCase.execute - 生成資金曲線失敗: {str(e)}")
                raise BacktestOperationError(f"生成資金曲線失敗: {str(e)}")
            
            # 計算 BacktestResult
            try:
                # 計算回撤與勝率
                from src.contexts.backtest.app.dtos.calculate_drawdown_and_win_rate_dto import CalculateDrawdownAndWinRateInputDTO
                drawdown_input = CalculateDrawdownAndWinRateInputDTO(backtest_id=backtest_task.backtest_id)
                drawdown_result = self.calculate_drawdown_and_win_rate_use_case.execute(drawdown_input)
                
                # 計算總報酬率（從 EquityCurve 計算）
                # 簡化：假設可以從 EquityCurve 計算
                total_return = 0.0  # TODO: 從 EquityCurve 計算
                
                # 儲存回測結果
                from src.contexts.backtest.app.dtos.save_backtest_result_dto import SaveBacktestResultInputDTO
                result_input = SaveBacktestResultInputDTO(
                    backtest_id=backtest_task.backtest_id,
                    win_rate=drawdown_result.win_rate,
                    max_drawdown=drawdown_result.max_drawdown,
                    total_return=total_return
                )
                self.save_backtest_result_use_case.execute(result_input)
                
                logger.info(f"ExecuteBarByBarBacktestUseCase.execute - 成功計算並儲存回測結果 backtest_id={backtest_task.backtest_id}")
            except Exception as e:
                logger.error(f"ExecuteBarByBarBacktestUseCase.execute - 計算回測結果失敗: {str(e)}")
                raise BacktestOperationError(f"計算回測結果失敗: {str(e)}")
            
            return ExecuteBarByBarBacktestOutputDTO(success=True)
            
        except (BacktestValidationError, BacktestOperationError):
            # 重新拋出應用層錯誤
            raise
        except Exception as e:
            logger.error(f"ExecuteBarByBarBacktestUseCase.execute - 未預期的錯誤: {str(e)}")
            raise BacktestOperationError(f"執行逐K回測失敗: {str(e)}")

