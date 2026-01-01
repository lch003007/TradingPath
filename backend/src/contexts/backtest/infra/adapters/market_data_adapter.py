"""
market_data_adapter.py - MarketData 外部服務適配器
實作 MarketDataService 介面，調用 MarketDataContext 的 Repository
"""

from datetime import date
from typing import List, Dict, Optional
from src.contexts.backtest.domain.services.market_data_service import MarketDataService
from src.contexts.market_data.domain.repositories.kline_repository import KlineRepository
from src.contexts.market_data.domain.repositories.stock_repository import StockRepository
from src.core.logger.logger import logger


class MarketDataAdapter(MarketDataService):
    """
    MarketData 外部服務適配器
    
    實作 MarketDataService 介面
    調用 MarketDataContext 的 Repository 來取得市場資料
    """
    
    def __init__(
        self,
        kline_repository: KlineRepository,
        stock_repository: StockRepository
    ):
        """
        初始化 MarketData 適配器
        
        Args:
            kline_repository: K 線儲存庫（用於取得股票價格）
            stock_repository: 股票儲存庫（用於取得股票列表）
        """
        self.kline_repository = kline_repository
        self.stock_repository = stock_repository
    
    def get_price(self, symbol: str, date: date) -> Optional[float]:
        """
        取得指定股票在指定日期的價格
        
        Args:
            symbol: 股票代碼
            date: 日期
            
        Returns:
            股票價格（> 0，使用收盤價）
            
        Raises:
            ValueError: 如果股票代碼不存在或日期無效
        """
        try:
            kline = self.kline_repository.find_by_symbol_and_date(symbol, date)
            
            if kline is None:
                raise ValueError(f"找不到股票 {symbol} 在日期 {date} 的 K 線資料")
            
            price = kline.close
            if price <= 0:
                raise ValueError(f"股票 {symbol} 在日期 {date} 的價格無效: {price}")
            
            logger.debug(f"MarketDataAdapter.get_price - 取得股票 {symbol} 在 {date} 的價格: {price}")
            return price
            
        except ValueError:
            raise
        except Exception as e:
            logger.error(f"MarketDataAdapter.get_price - 取得股票 {symbol} 在 {date} 的價格時發生錯誤: {str(e)}")
            raise ValueError(f"取得股票價格失敗: {str(e)}")
    
    def get_kline_fields(self, symbol: str, date: date) -> Optional[Dict[str, float]]:
        """
        取得指定股票在指定日期的 OHLCV 欄位
        
        Returns:
            OHLCV 欄位字典，如果資料不存在（例如假日）則返回 None
        """
        try:
            kline = self.kline_repository.find_by_symbol_and_date(symbol, date)
            if kline is None:
                return None  # 假日或無資料時返回 None，不拋出異常
            
            fields = {
                "open": kline.open,
                "high": kline.high,
                "low": kline.low,
                "close": kline.close,
                "volume": kline.volume,
            }
            # 簡單驗證
            if fields["close"] is None or fields["close"] <= 0:
                return None  # 價格無效時也返回 None
            return fields
        except Exception as e:
            logger.warn(f"MarketDataAdapter.get_kline_fields - 取得股票 {symbol} 在 {date} 的 OHLCV 時發生錯誤: {str(e)}")
            return None  # 發生錯誤時返回 None，不中斷流程
    
    def get_kline_fields_batch(self, symbol: str, start_date: date, end_date: date) -> Dict[date, Dict[str, float]]:
        """
        批次取得指定股票在指定日期範圍內的所有 OHLCV 欄位
        
        Returns:
            字典，key 為 date，value 為 OHLCV 欄位字典
            只有存在資料的日期會包含在字典中（假日等會自動跳過）
        """
        try:
            # 使用 Repository 的 find_by_symbol 方法批次查詢
            klines = self.kline_repository.find_by_symbol(
                symbol=symbol,
                start_date=start_date,
                end_date=end_date
            )
            
            result = {}
            for kline in klines:
                # 確保日期在範圍內
                if start_date <= kline.date <= end_date:
                    if kline.close is not None and kline.close > 0:
                        result[kline.date] = {
                            "open": kline.open,
                            "high": kline.high,
                            "low": kline.low,
                            "close": kline.close,
                            "volume": kline.volume,
                        }
            
            logger.debug(f"MarketDataAdapter.get_kline_fields_batch - 取得股票 {symbol} 在 {start_date} 到 {end_date} 範圍內的 {len(result)} 筆 K 線資料")
            return result
            
        except Exception as e:
            logger.error(f"MarketDataAdapter.get_kline_fields_batch - 批次取得股票 {symbol} 的 K 線資料時發生錯誤: {str(e)}")
            return {}  # 發生錯誤時返回空字典
    
    def get_universe(self) -> List[str]:
        """
        取得所有可交易的股票列表（股票池）
        
        Returns:
            股票代碼列表（只包含 is_active=True 的股票）
        """
        try:
            stocks = self.stock_repository.find_all(is_active=True)
            symbols = [stock.symbol for stock in stocks]
            
            logger.info(f"MarketDataAdapter.get_universe - 取得 {len(symbols)} 個可交易股票")
            return symbols
            
        except Exception as e:
            logger.error(f"MarketDataAdapter.get_universe - 取得股票列表時發生錯誤: {str(e)}")
            raise ValueError(f"取得股票列表失敗: {str(e)}")
    
    def get_universe_by_exchanges(self, exchanges: List[str]) -> List[str]:
        """
        根據交易所列表取得可交易的股票列表
        
        Args:
            exchanges: 交易所代碼列表（例如 ['NASDAQ', 'NYSE']）
        
        Returns:
            股票代碼列表（只包含 is_active=True 的股票）
        """
        try:
            stocks = self.stock_repository.find_by_exchanges(exchanges=exchanges, is_active=True)
            symbols = [stock.symbol for stock in stocks]
            
            logger.info(f"MarketDataAdapter.get_universe_by_exchanges - 取得 {len(symbols)} 個可交易股票（交易所: {exchanges}）")
            return symbols
            
        except Exception as e:
            logger.error(f"MarketDataAdapter.get_universe_by_exchanges - 取得股票列表時發生錯誤: {str(e)}")
            raise ValueError(f"取得股票列表失敗: {str(e)}")
    
    def get_kline_fields_batch_multi_symbols(
        self,
        symbols: List[str],
        start_date: date,
        end_date: date
    ) -> Dict[str, Dict[date, Dict[str, float]]]:
        """
        批次取得多個股票在指定日期範圍內的所有 OHLCV 欄位
        
        Args:
            symbols: 股票代碼列表
            start_date: 開始日期（包含）
            end_date: 結束日期（包含）
            
        Returns:
            字典，key 為 symbol，value 為字典（key 為 date，value 為 OHLCV 欄位）
            只有存在資料的日期會包含在字典中（假日等會自動跳過）
        """
        try:
            # 一次性批量查詢所有股票的 K 線資料（使用 IN 操作符）
            klines_by_symbol = self.kline_repository.find_by_symbols(
                symbols=symbols,
                start_date=start_date,
                end_date=end_date
            )
            
            result: Dict[str, Dict[date, Dict[str, float]]] = {}
            
            # 將 K 線實體轉換為字典格式
            for symbol, klines in klines_by_symbol.items():
                symbol_data = {}
                for kline in klines:
                    # 確保日期在範圍內
                    if start_date <= kline.date <= end_date:
                        if kline.close is not None and kline.close > 0:
                            symbol_data[kline.date] = {
                                "open": kline.open,
                                "high": kline.high,
                                "low": kline.low,
                                "close": kline.close,
                                "volume": kline.volume,
                            }
                
                result[symbol] = symbol_data
            
            total_records = sum(len(data) for data in result.values())
            logger.info(f"MarketDataAdapter.get_kline_fields_batch_multi_symbols - 一次性批量取得 {len(symbols)} 個股票在 {start_date} 到 {end_date} 範圍內的共 {total_records} 筆 K 線資料")
            return result
            
        except Exception as e:
            logger.error(f"MarketDataAdapter.get_kline_fields_batch_multi_symbols - 批次取得多個股票的 K 線資料時發生錯誤: {str(e)}")
            return {}  # 發生錯誤時返回空字典

