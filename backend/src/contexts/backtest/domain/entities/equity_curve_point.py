"""
equity_curve_point.py - EquityCurvePoint 實體
定義每日資金曲線節點領域實體和業務邏輯
"""

from dataclasses import dataclass
from datetime import date
from typing import Optional

from src.contexts.backtest.domain.errors.backtest_errors import EquityCurvePointError


@dataclass
class EquityCurvePoint:
    """
    EquityCurvePoint 領域實體
    
    每日資金曲線節點，equity = 現金 + 全部持倉市值
    封裝資金曲線點的業務邏輯和狀態變更
    
    責任：
    - 管理資金曲線點的基本資訊
    - 驗證資金曲線點資料的合法性
    - 提供資金曲線點的操作方法
    
    使用場景：
    - 回測引擎記錄每日資金狀態時
    - 查詢資金曲線時
    - 計算最大回撤時
    """
    backtest_id: int
    date: date
    equity: float
    drawdown: float
    
    @staticmethod
    def create(
        backtest_id: int,
        date: date,
        equity: float,
        drawdown: float = 0.0
    ) -> "EquityCurvePoint":
        """
        建立新的資金曲線點實體
        
        Args:
            backtest_id: 回測任務 ID（整數）
            date: 日期
            equity: 資金總額（現金 + 全部持倉市值，必須 >= 0）
            drawdown: 回撤金額（預設為 0.0，必須 >= 0）
            
        Returns:
            新的 EquityCurvePoint 實體
            
        Raises:
            EquityCurvePointError: 資金曲線點資料不合法
        """
        # 驗證回測任務 ID
        if backtest_id is None or backtest_id <= 0:
            raise EquityCurvePointError("Backtest ID must be a positive integer")
        
        # 驗證資金總額
        if equity < 0:
            raise EquityCurvePointError(f"Equity must be greater than or equal to 0, got {equity}")
        
        # 驗證回撤金額
        if drawdown < 0:
            raise EquityCurvePointError(f"Drawdown must be greater than or equal to 0, got {drawdown}")
        
        return EquityCurvePoint(
            backtest_id=backtest_id,
            date=date,
            equity=equity,
            drawdown=drawdown
        )
    
    def update_equity(self, new_equity: float) -> None:
        """
        更新資金總額
        
        Args:
            new_equity: 新的資金總額（必須 >= 0）
            
        Raises:
            EquityCurvePointError: 如果更新後資料不合法
        """
        if new_equity < 0:
            raise EquityCurvePointError(f"Equity must be greater than or equal to 0, got {new_equity}")
        
        self.equity = new_equity
    
    def update_drawdown(self, new_drawdown: float) -> None:
        """
        更新回撤金額
        
        Args:
            new_drawdown: 新的回撤金額（必須 >= 0）
            
        Raises:
            EquityCurvePointError: 如果更新後資料不合法
        """
        if new_drawdown < 0:
            raise EquityCurvePointError(f"Drawdown must be greater than or equal to 0, got {new_drawdown}")
        
        self.drawdown = new_drawdown

