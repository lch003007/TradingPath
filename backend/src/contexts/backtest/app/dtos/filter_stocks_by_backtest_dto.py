"""
filter_stocks_by_backtest_dto.py - 基於回測結果篩選股票 DTO
定義基於回測結果篩選股票的輸入和輸出 DTO
"""

from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import date


class FilterStocksByBacktestInputDTO(BaseModel):
    """
    基於回測結果篩選股票輸入 DTO
    
    包含：
    - capital_config_id: 資金池配置 ID
    - use_exchanges: 是否使用交易所選項（True: 使用 exchanges，False: 使用 stock_pool_id）
    - exchanges: 交易所列表（當 use_exchanges=True 時使用，預設為 ['NASDAQ', 'NYSE']）
    - stock_pool_id: 股票池 ID（當 use_exchanges=False 時使用）
    - stock_pool_type: 股票池類型（當 use_exchanges=False 時使用，例如 'system' 或 'user'）
    - strategy_id: 策略 ID
    - start_date: 開始日期
    - end_date: 結束日期
    - use_integer_shares: 是否使用整數股數
    - min_annualized_return: 最小年化報酬率（百分比，例如 15.0 表示 15%）
    - min_total_return: 最小總收益（百分比，例如 15.0 表示 15%）
    - min_win_rate: 最小勝率（百分比，例如 60.0 表示 60%）
    """
    capital_config_id: int = Field(..., gt=0, description="資金池配置 ID")
    use_exchanges: bool = Field(..., description="是否使用交易所選項。True: 使用 exchanges；False: 使用 stock_pool_id")
    exchanges: Optional[List[str]] = Field(default=None, description="交易所列表（當 use_exchanges=True 時使用，預設為 ['NASDAQ', 'NYSE']）")
    stock_pool_id: Optional[int] = Field(default=1, gt=0, description="股票池 ID（當 use_exchanges=False 時使用，預設為 1）")
    stock_pool_type: Optional[str] = Field(default="default", description="股票池類型（當 use_exchanges=False 時使用，預設為 'default'，可選 'default' 或 'user'）")
    strategy_id: int = Field(..., gt=0, description="策略 ID")
    start_date: date = Field(..., description="開始日期")
    end_date: date = Field(..., description="結束日期")
    use_integer_shares: bool = Field(default=True, description="是否使用整數股數。True: 按能買的整數股數購買（向下取整）；False: 實際 all in（可能有小數股數）")
    min_annualized_return: Optional[float] = Field(None, description="最小年化報酬率（百分比，例如 15.0 表示 15%）")
    min_total_return: Optional[float] = Field(None, description="最小總收益（百分比，例如 15.0 表示 15%）")
    min_win_rate: Optional[float] = Field(None, description="最小勝率（百分比，例如 60.0 表示 60%）")
    
    class Config:
        json_schema_extra = {
            "example": {
                "capital_config_id": 1,
                "use_exchanges": True,
                "exchanges": ["NASDAQ", "NYSE"],
                "stock_pool_id": 1,
                "stock_pool_type": "default",
                "strategy_id": 1,
                "start_date": "2024-01-01",
                "end_date": "2024-12-31",
                "use_integer_shares": True,
                "min_annualized_return": 15.0,
                "min_total_return": 10.0,
                "min_win_rate": 60.0
            }
        }


class FilterStocksByBacktestOutputDTO(BaseModel):
    """
    基於回測結果篩選股票輸出 DTO
    
    包含：
    - success: 是否成功
    - filtered_symbols: 符合條件的股票代碼列表
    """
    success: bool = Field(..., description="是否成功")
    filtered_symbols: List[str] = Field(default_factory=list, description="符合條件的股票代碼列表")
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "filtered_symbols": ["AAPL", "MSFT", "GOOGL"]
            }
        }

