"""
execute_stock_pool_backtest_dto.py - 執行股票池回測 DTO
定義執行股票池回測的輸入和輸出 DTO
"""

from pydantic import BaseModel, Field
from typing import List, Dict, Optional
from datetime import date


class TradeRecordDTO(BaseModel):
    """交易記錄 DTO"""
    trade_date: date = Field(..., description="交易日期")
    action: str = Field(..., description="交易動作：BUY 或 SELL")
    price: float = Field(..., description="股票單價")
    quantity: float = Field(..., description="交易數量")
    profit_loss: Optional[float] = Field(None, description="盈虧百分比（僅 SELL 時有，例如 15.00 表示 15%，-5.50 表示 -5.5%）")
    indicators: Dict[str, float] = Field(default_factory=dict, description="當日所有指標值（用於驗證策略邏輯）")


class StockBacktestResultDTO(BaseModel):
    """單一股票回測結果 DTO"""
    symbol: str = Field(..., description="股票代碼")
    annualized_return: float = Field(..., description="年化報酬率（百分比，例如 15.00 表示 15%）")
    total_return: float = Field(..., description="總收益（百分比，例如 15.00 表示 15%）")
    max_profit: float = Field(..., description="最大單次收益（百分比，例如 25.50 表示 25.5%）")
    max_loss: float = Field(..., description="最大單次虧損（百分比，例如 -10.20 表示 -10.2%）")
    win_rate: float = Field(..., description="勝率（百分比，例如 60.00 表示 60%）")
    trade_records: List[TradeRecordDTO] = Field(default_factory=list, description="交易記錄列表")


class ExecuteStockPoolBacktestInputDTO(BaseModel):
    """
    執行股票池回測輸入 DTO
    
    包含：
    - capital_config_id: 資金池配置 ID
    - stock_pool_id: 股票池 ID
    - stock_pool_type: 股票池類型（'default' 或 'user'）
    - strategy_id: 策略 ID
    - start_date: 開始日期
    - end_date: 結束日期
    """
    capital_config_id: int = Field(..., gt=0, description="資金池配置 ID")
    stock_pool_id: int = Field(..., gt=0, description="股票池 ID")
    stock_pool_type: str = Field(..., description="股票池類型（'default' 或 'user'）", examples=["default"])
    strategy_id: int = Field(..., gt=0, description="策略 ID")
    start_date: date = Field(..., description="開始日期")
    end_date: date = Field(..., description="結束日期")
    use_integer_shares: bool = Field(default=True, description="是否使用整數股數。True: 按能買的整數股數購買（向下取整）；False: 實際 all in（可能有小數股數）")
    
    class Config:
        json_schema_extra = {
            "example": {
                "capital_config_id": 1,
                "stock_pool_id": 1,
                "stock_pool_type": "default",
                "strategy_id": 1,
                "start_date": "2024-01-01",
                "end_date": "2024-12-31",
                "use_integer_shares": True
            }
        }


class ExecuteStockPoolBacktestOutputDTO(BaseModel):
    """
    執行股票池回測輸出 DTO
    
    包含：
    - success: 是否成功
    - initial_capital: 初始資金
    - results: 每個股票的回測結果列表
    """
    success: bool = Field(..., description="是否成功")
    initial_capital: float = Field(..., description="初始資金")
    results: List[StockBacktestResultDTO] = Field(default_factory=list, description="每個股票的回測結果列表")
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "initial_capital": 100000.0,
                "results": [
                    {
                        "symbol": "AAPL",
                        "annualized_return": 0.15,
                        "total_return": 0.15,
                        "max_profit": 0.05,
                        "max_loss": -0.02,
                        "win_rate": 0.6,
                        "trade_records": []
                    }
                ]
            }
        }

