"""
calculate_drawdown_and_win_rate_use_case.py - 計算回撤與勝率 Use Case
實作計算回撤與勝率的業務邏輯
"""

from src.contexts.backtest.app.dtos.calculate_drawdown_and_win_rate_dto import (
    CalculateDrawdownAndWinRateInputDTO,
    CalculateDrawdownAndWinRateOutputDTO
)
from src.contexts.backtest.app.errors import BacktestValidationError, BacktestOperationError
from src.contexts.backtest.domain.repositories.equity_curve_repository import EquityCurveRepository
from src.contexts.backtest.domain.repositories.trade_record_repository import TradeRecordRepository
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class CalculateDrawdownAndWinRateUseCase:
    """
    計算回撤與勝率 Use Case
    
    流程：
    1. 讀取 EquityCurvePoint
    2. 計算 maxDrawdown
    3. 計算 winRate
    
    錯誤：
    - BacktestValidationError: 查詢參數驗證失敗
    - BacktestOperationError: 計算回撤與勝率操作失敗
    """
    
    def __init__(
        self,
        equity_curve_repository: EquityCurveRepository,
        trade_record_repository: TradeRecordRepository
    ):
        """
        初始化 CalculateDrawdownAndWinRateUseCase
        
        Args:
            equity_curve_repository: 資金曲線儲存庫
            trade_record_repository: 交易紀錄儲存庫
        """
        self.equity_curve_repository = equity_curve_repository
        self.trade_record_repository = trade_record_repository
    
    @handle_app_errors
    def execute(self, input_dto: CalculateDrawdownAndWinRateInputDTO) -> CalculateDrawdownAndWinRateOutputDTO:
        """
        執行計算回撤與勝率流程
        
        Args:
            input_dto: 計算回撤與勝率輸入 DTO
            
        Returns:
            CalculateDrawdownAndWinRateOutputDTO: 計算回撤與勝率輸出 DTO
            
        Raises:
            BacktestValidationError: 查詢參數驗證失敗
            BacktestOperationError: 計算回撤與勝率操作失敗
        """
        logger.info(f"CalculateDrawdownAndWinRateUseCase.execute - 開始計算回撤與勝率 backtest_id={input_dto.backtest_id}")
        
        try:
            # 驗證輸入資料
            if not input_dto.backtest_id or not input_dto.backtest_id.strip():
                raise BacktestValidationError("回測任務 ID 不可為空")
            
            # 讀取 EquityCurvePoint
            try:
                equity_points = self.equity_curve_repository.find_by_backtest_id(input_dto.backtest_id)
                
                if not equity_points:
                    logger.warn(f"CalculateDrawdownAndWinRateUseCase.execute - 沒有資金曲線點 backtest_id={input_dto.backtest_id}")
                    # 如果沒有資金曲線點，返回預設值
                    return CalculateDrawdownAndWinRateOutputDTO(
                        win_rate=0.0,
                        max_drawdown=0.0
                    )
                
                # 計算 maxDrawdown（從 EquityCurvePoint 中取得最大值）
                max_drawdown = max((point.drawdown for point in equity_points), default=0.0)
                
                logger.info(f"CalculateDrawdownAndWinRateUseCase.execute - 計算最大回撤 backtest_id={input_dto.backtest_id} max_drawdown={max_drawdown}")
            except Exception as e:
                logger.error(f"CalculateDrawdownAndWinRateUseCase.execute - 讀取資金曲線失敗: {str(e)}")
                raise BacktestOperationError(f"計算回撤失敗: {str(e)}")
            
            # 讀取 TradeRecord 計算 winRate
            try:
                trade_records = self.trade_record_repository.find_by_backtest_id(input_dto.backtest_id)
                
                if not trade_records:
                    logger.warn(f"CalculateDrawdownAndWinRateUseCase.execute - 沒有交易紀錄 backtest_id={input_dto.backtest_id}")
                    return CalculateDrawdownAndWinRateOutputDTO(
                        win_rate=0.0,
                        max_drawdown=max_drawdown
                    )
                
                # 計算勝率：需要分析交易對（買入和賣出配對）
                # 簡化版本：計算所有賣出交易的盈虧
                buy_records = [r for r in trade_records if r.is_buy()]
                sell_records = [r for r in trade_records if r.is_sell()]
                
                # 配對買賣交易計算盈虧
                profitable_trades = 0
                total_trades = 0
                
                # 簡化計算：假設按順序配對（實際應該按 symbol 和日期配對）
                # 這裡使用簡化邏輯，實際應該實現更複雜的配對邏輯
                if len(buy_records) > 0 and len(sell_records) > 0:
                    # 按 symbol 分組計算
                    symbol_buys = {}
                    for buy in buy_records:
                        if buy.symbol not in symbol_buys:
                            symbol_buys[buy.symbol] = []
                        symbol_buys[buy.symbol].append(buy)
                    
                    for sell in sell_records:
                        if sell.symbol in symbol_buys and symbol_buys[sell.symbol]:
                            buy = symbol_buys[sell.symbol].pop(0)
                            total_trades += 1
                            # 計算盈虧（簡化：賣出價格 - 買入價格）
                            profit = (sell.price - buy.price) * sell.quantity - sell.fee - buy.fee
                            if profit > 0:
                                profitable_trades += 1
                
                win_rate = profitable_trades / total_trades if total_trades > 0 else 0.0
                
                logger.info(f"CalculateDrawdownAndWinRateUseCase.execute - 計算勝率 backtest_id={input_dto.backtest_id} win_rate={win_rate} total_trades={total_trades}")
            except Exception as e:
                logger.error(f"CalculateDrawdownAndWinRateUseCase.execute - 計算勝率失敗: {str(e)}")
                raise BacktestOperationError(f"計算勝率失敗: {str(e)}")
            
            return CalculateDrawdownAndWinRateOutputDTO(
                win_rate=win_rate,
                max_drawdown=max_drawdown
            )
            
        except (BacktestValidationError, BacktestOperationError):
            # 重新拋出應用層錯誤
            raise
        except Exception as e:
            logger.error(f"CalculateDrawdownAndWinRateUseCase.execute - 未預期的錯誤: {str(e)}")
            raise BacktestOperationError(f"計算回撤與勝率失敗: {str(e)}")

