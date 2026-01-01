"""
execute_bar_by_bar_backtest_use_case.py - 執行逐K回測 Use Case
實作執行逐K回測的業務邏輯
"""

from datetime import date, timedelta
from typing import List, Optional, Dict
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
from src.contexts.backtest.domain.repositories.equity_curve_repository import EquityCurveRepository
from src.contexts.backtest.domain.repositories.trade_record_repository import TradeRecordRepository
from src.contexts.backtest.domain.repositories.position_snapshot_repository import PositionSnapshotRepository
from src.contexts.backtest.domain.entities.trade_record import TradeRecord
from src.contexts.backtest.domain.entities.equity_curve_point import EquityCurvePoint
from src.contexts.backtest.domain.entities.position_snapshot import PositionSnapshot
from src.contexts.backtest.domain.entities.value_objects.trade_action import TradeAction
from src.contexts.backtest.domain.errors.backtest_errors import TradeRecordError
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
        save_backtest_result_use_case: SaveBacktestResultUseCase,
        equity_curve_repository: EquityCurveRepository,
        trade_record_repository: TradeRecordRepository,
        position_snapshot_repository: PositionSnapshotRepository,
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
        self.equity_curve_repository = equity_curve_repository
        self.trade_record_repository = trade_record_repository
        self.position_snapshot_repository = position_snapshot_repository
    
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
            # 驗證輸入資料（DTO的Pydantic驗證已經處理了ID必須是正整數）
            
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
            
            # 初始化資金池與持倉（以回測開始時的現金與空倉為基準）
            capital_pool = self.user_capital_pool_repository.find_by_id(backtest_task.user_capital_pool_id)
            if not capital_pool:
                raise BacktestOperationError(f"找不到資金池: {backtest_task.user_capital_pool_id}")
            available_capital = float(capital_pool.get("current_capital", 0.0))
            if available_capital <= 0:
                raise BacktestOperationError("資金池可用資金必須大於 0")
            positions: Dict[str, Dict[str, float]] = {}
            
            # 逐日對每個 symbol 呼叫 StrategyLanguageService.evaluate(strategyId, symbol, date)
            try:
                current_date = backtest_task.start_date
                end_date = backtest_task.end_date
                
                max_equity_seen = available_capital
                while current_date <= end_date:
                    logger.info(f"ExecuteBarByBarBacktestUseCase.execute - 處理日期 {current_date} backtest_id={backtest_task.backtest_id}")
                    
                    # 對每個 symbol 評估策略（當日收盤後），交易執行日為下一交易日
                    execution_date = current_date + timedelta(days=1)
                    if execution_date > end_date:
                        break
                    
                    for symbol in symbols:
                        try:
                            # 呼叫 StrategyLanguageService.evaluate(strategyId, symbol, date)
                            evaluation_result = self.strategy_language_service.evaluate(
                                strategy_id=backtest_task.strategy_id,
                                symbol=symbol,
                                date=current_date
                            )
                            
                            signal = evaluation_result.get("signal")
                            price_source = evaluation_result.get("price_source") or "close"
                            order_pct = evaluation_result.get("order_pct")
                            sell_pct = evaluation_result.get("sell_pct")

                            # 取得次日價格（按 price_source）
                            try:
                                exec_kline = self.market_data_service.get_kline_fields(symbol, execution_date)
                                exec_price = exec_kline.get(price_source)
                                if exec_price is None or exec_price <= 0:
                                    raise ValueError(f"無效價格 price_source={price_source}")
                            except Exception as e:
                                logger.warn(f"回測取得成交價失敗 symbol={symbol} date={execution_date}: {e}")
                                continue

                            # BUY：需無持倉且有資金
                            if signal == "BUY" and symbol not in positions:
                                pct = order_pct if order_pct is not None else 1.0
                                pct = max(0.0, min(1.0, pct))
                                if pct <= 0:
                                    continue
                                buy_budget = available_capital * pct
                                if buy_budget <= 0:
                                    continue
                                qty = buy_budget / exec_price
                                if qty <= 0:
                                    continue
                                available_capital -= exec_price * qty
                                positions[symbol] = {
                                    "quantity": qty,
                                    "avg_price": exec_price,
                                    "last_trade_price": exec_price,
                                }
                                self._append_trade_record(
                                    backtest_id=backtest_task.backtest_id,
                                    symbol=symbol,
                                    trade_date=execution_date,
                                    action="BUY",
                                    price=exec_price,
                                    quantity=qty,
                                )
                                logger.info(f"BUY exec symbol={symbol} qty={qty:.4f} price={exec_price} cap_left={available_capital}")

                            # SELL：需有持倉
                            elif signal == "SELL" and symbol in positions:
                                pos = positions[symbol]
                                qty_have = pos["quantity"]
                                if qty_have <= 0:
                                    continue
                                pct = sell_pct if sell_pct is not None else 1.0
                                pct = max(0.0, min(1.0, pct))
                                if pct <= 0:
                                    continue
                                qty = qty_have * pct
                                proceeds = exec_price * qty
                                available_capital += proceeds
                                remain_qty = qty_have - qty
                                if remain_qty <= 0:
                                    positions.pop(symbol, None)
                                else:
                                    positions[symbol]["quantity"] = remain_qty
                                    positions[symbol]["last_trade_price"] = exec_price
                                self._append_trade_record(
                                    backtest_id=backtest_task.backtest_id,
                                    symbol=symbol,
                                    trade_date=execution_date,
                                    action="SELL",
                                    price=exec_price,
                                    quantity=qty,
                                )
                                logger.info(f"SELL exec symbol={symbol} qty={qty:.4f} price={exec_price} cap_left={available_capital}")
                        
                        except Exception as e:
                            logger.warn(f"ExecuteBarByBarBacktestUseCase.execute - 處理 symbol={symbol} date={current_date} 失敗: {str(e)}")
                            # 繼續處理下一個 symbol
                            continue
                    
                    # 記錄當日 PositionSnapshot
                    for psym, pinfo in positions.items():
                        try:
                            kf = self.market_data_service.get_kline_fields(psym, current_date)
                            close_price = kf.get("close")
                            if close_price is None or close_price <= 0:
                                continue
                            snap = PositionSnapshot.create(
                                backtest_id=backtest_task.backtest_id,
                                symbol=psym,
                                date=current_date,
                                quantity=pinfo.get("quantity", 0.0),
                                avg_price=pinfo.get("avg_price", 0.0),
                                value=close_price * pinfo.get("quantity", 0.0),
                            )
                            self.position_snapshot_repository.save(snap)
                        except Exception as e:
                            logger.warn(f"紀錄持倉快照失敗 symbol={psym} date={current_date}: {e}")

                    # 記錄當日 equity（現金 + 當日持倉市值），並計算 drawdown
                    equity = available_capital
                    for psym, pinfo in positions.items():
                        try:
                            kf = self.market_data_service.get_kline_fields(psym, current_date)
                            equity += kf.get("close", 0) * pinfo.get("quantity", 0)
                        except Exception:
                            continue
                    if equity > max_equity_seen:
                        max_equity_seen = equity
                    drawdown = 0.0
                    if max_equity_seen > 0:
                        drawdown = (max_equity_seen - equity) / max_equity_seen
                    try:
                        eq_point = EquityCurvePoint.create(
                            backtest_id=backtest_task.backtest_id,
                            date=current_date,
                            equity=equity,
                            drawdown=drawdown,
                        )
                        self.equity_curve_repository.save(eq_point)
                    except Exception as e:
                        logger.warn(f"紀錄資金曲線失敗 date={current_date}: {e}")
                    
                    # 移到下一個交易日
                    current_date += timedelta(days=1)
                
                logger.info(f"ExecuteBarByBarBacktestUseCase.execute - 完成逐日處理 backtest_id={backtest_task.backtest_id}")
            except Exception as e:
                logger.error(f"ExecuteBarByBarBacktestUseCase.execute - 逐日處理失敗: {str(e)}")
                raise BacktestOperationError(f"逐日處理失敗: {str(e)}")
            
            # 計算 BacktestResult
            try:
                # 計算回撤與勝率
                from src.contexts.backtest.app.dtos.calculate_drawdown_and_win_rate_dto import CalculateDrawdownAndWinRateInputDTO
                drawdown_input = CalculateDrawdownAndWinRateInputDTO(backtest_id=backtest_task.backtest_id)
                drawdown_result = self.calculate_drawdown_and_win_rate_use_case.execute(drawdown_input)
                
                total_return, annualized_return, max_single_gain, max_single_loss = self._compute_returns(backtest_task.backtest_id)
                
                # 儲存回測結果
                from src.contexts.backtest.app.dtos.save_backtest_result_dto import SaveBacktestResultInputDTO
                result_input = SaveBacktestResultInputDTO(
                    backtest_id=backtest_task.backtest_id,
                    win_rate=drawdown_result.win_rate,
                    max_drawdown=drawdown_result.max_drawdown,
                    total_return=total_return,
                    annualized_return=annualized_return,
                    max_single_gain=max_single_gain,
                    max_single_loss=max_single_loss,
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

    def _compute_returns(self, backtest_id: int):
        """
        從資金曲線計算：
        - total_return：最後 / 最初 - 1
        - annualized_return：按天數換算
        - max_single_gain / max_single_loss：以每日 equity 變動率的最大/最小值
        """
        points = self.equity_curve_repository.find_by_backtest_id(backtest_id)
        if not points:
            raise BacktestOperationError("找不到資金曲線資料，無法計算報酬")
        
        points = sorted(points, key=lambda p: p.date)
        first_eq = points[0].equity
        last_eq = points[-1].equity
        if first_eq <= 0:
            raise BacktestOperationError("首日 equity 無效，無法計算報酬")
        
        total_return = (last_eq - first_eq) / first_eq
        
        day_span = (points[-1].date - points[0].date).days
        if day_span > 0:
            annualized_return = (1 + total_return) ** (365 / day_span) - 1
        else:
            annualized_return = total_return
        
        daily_returns = []
        for i in range(1, len(points)):
            prev = points[i - 1].equity
            curr = points[i].equity
            if prev > 0:
                daily_returns.append(curr / prev - 1)
        max_single_gain = max(daily_returns) if daily_returns else None
        max_single_loss = min(daily_returns) if daily_returns else None
        
        return total_return, annualized_return, max_single_gain, max_single_loss

    def _append_trade_record(self, backtest_id: int, symbol: str, trade_date: date, action: str, price: float, quantity: float):
        try:
            trade_action = TradeAction.create(action)
            trade_record = TradeRecord.create(
                backtest_id=backtest_id,
                symbol=symbol,
                date=trade_date,
                action=trade_action,
                price=price,
                quantity=quantity,
                fee=0.0,
            )
            self.trade_record_repository.save(trade_record)
        except TradeRecordError as e:
            logger.warn(f"寫入交易紀錄失敗: {e}")
        except Exception as e:
            logger.warn(f"寫入交易紀錄失敗: {e}")

