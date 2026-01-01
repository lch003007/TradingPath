"""
tiingo_market_data_source.py - Tiingo Market Data Source 實作
使用 Tiingo API 實作 MarketDataSource 介面
"""

import os
import requests
from datetime import date, datetime
from typing import List, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed

import pandas as pd
from tiingo import TiingoClient

from src.contexts.market_data.domain.entities.stock import Stock as StockEntity
from src.contexts.market_data.domain.entities.kline_daily import KlineDaily as KlineDailyEntity
from src.contexts.market_data.domain.entities.fundamental_record import FundamentalRecord as FundamentalRecordEntity
from src.contexts.market_data.domain.entities.value_objects import MarketStockSnapshot
from src.contexts.market_data.domain.repositories.market_data_source import MarketDataSource
from src.contexts.market_data.domain.errors import MarketSynchronizationError
from src.core.logger.logger import logger
from src.core.config import settings


class TiingoMarketDataSource(MarketDataSource):
    """
    Tiingo Market Data Source 實作
    
    使用 Tiingo API 取得市場資料
    實作 MarketDataSource 介面
    """
    
    def __init__(
        self,
        base_url: str = None,
        token: str = None
    ):
        """
        初始化 Tiingo Market Data Source
        
        Args:
            base_url: Tiingo API 基礎 URL
            token: Tiingo API Token
        """
        # 優先使用參數，其次環境變數，最後才是內建預設
        self.base_url = (base_url or settings.ai.tiingo_base_url or "https://api.tiingo.com").rstrip("/")
        # TIINGO_API_TOKEN 在環境變數設定；若未設定則使用參數；再不行才落回原內建 token（建議務必設環境變數）
        self.token = token or os.getenv("TIINGO_API_TOKEN") or "5d819d8d710e773a0a29226ed61a63a26ed84a4b"

        # 初始化 TiingoClient
        client_config = {
            "api_key": self.token,
            "session": requests.Session(),
            "timeout": 30,
        }
        # TiingoClient 允許指定 base_url（預設 https://api.tiingo.com）
        if self.base_url:
            client_config["base_url"] = self.base_url

        self.client = TiingoClient(client_config)
    
    def get_available_stocks(self) -> MarketStockSnapshot:
        """
        取得可用的股票清單快照
        
        Returns:
            市場股票清單快照
            
        Raises:
            MarketSynchronizationError: 無法取得股票清單
        """
        try:
            # 使用 TiingoClient 的 list_stock_tickers 方法取得所有股票清單
            ticker_data = self.client.list_stock_tickers()
            
            if not ticker_data:
                raise MarketSynchronizationError("No stocks available from Tiingo API")
            
            # 提取 symbols 和保留完整 ticker 資料
            symbols = [item.get("ticker", "") for item in ticker_data if item.get("ticker")]
            # 過濾掉沒有 ticker 的項目
            filtered_ticker_data = [item for item in ticker_data if item.get("ticker")]
            
            if not symbols:
                raise MarketSynchronizationError("No valid tickers found in Tiingo API response")
            
            snapshot = MarketStockSnapshot(
                symbols=symbols,
                ticker_data=filtered_ticker_data,
                timestamp=datetime.utcnow()
            )
            
            logger.info(f"Fetched {len(symbols)} stocks from Tiingo API")
            return snapshot
            
        except requests.RequestException as e:
            logger.error(f"Failed to fetch stock list from Tiingo API: {str(e)}")
            raise MarketSynchronizationError(f"Failed to fetch stock list: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error fetching stock list: {str(e)}")
            raise MarketSynchronizationError(f"Unexpected error: {str(e)}")
    
    def get_stock_info(self, symbol: str) -> Optional[StockEntity]:
        """
        取得股票基本資訊
        
        Args:
            symbol: 股票代碼
            
        Returns:
            股票實體，如果不存在則回傳 None
            
        Raises:
            MarketSynchronizationError: 無法取得股票資訊
        """
        try:
            data = self.client.get_ticker_metadata(symbol.upper())
            
            # 從 Tiingo API 回應建立 Stock 實體
            stock = StockEntity.create(
                symbol=data.get("ticker", symbol.upper()),
                name=data.get("name", symbol.upper()),
                listed_date=datetime.strptime(data.get("startDate", "2000-01-01"), "%Y-%m-%d").date(),
                exchange=data.get("exchange", "UNKNOWN"),
                is_active=True
            )
            
            logger.debug(f"Fetched stock info for {symbol} from Tiingo API")
            return stock
            
        except Exception as e:
            # 檢查是否為 404 錯誤（股票不存在）
            error_str = str(e).lower()
            if "404" in error_str or "not found" in error_str:
                logger.info(f"Stock {symbol} not found in Tiingo API")
                return None
            
            logger.error(f"Failed to fetch stock info for {symbol} from Tiingo API: {str(e)}")
            raise MarketSynchronizationError(f"Failed to fetch stock info for {symbol}: {str(e)}")
    
    def get_kline_data(
        self,
        symbol: str,
        start_date: date,
        end_date: date
    ) -> List[KlineDailyEntity]:
        """
        取得 K 線資料
        
        Args:
            symbol: 股票代碼
            start_date: 開始日期
            end_date: 結束日期
            
        Returns:
            K 線資料列表
            
        Raises:
            MarketSynchronizationError: 無法取得 K 線資料
        """
        try:
            data = self.client.get_ticker_price(
                symbol.upper(),
                startDate=start_date.strftime("%Y-%m-%d"),
                endDate=end_date.strftime("%Y-%m-%d"),
                frequency="daily",
                fmt="json"
            )
            klines = []
            
            for item in data:
                try:
                    kline = KlineDailyEntity.create(
                        symbol=symbol.upper(),
                        date=datetime.strptime(item["date"], "%Y-%m-%dT%H:%M:%S.%fZ").date(),
                        open=float(item.get("open", 0)),
                        high=float(item.get("high", 0)),
                        low=float(item.get("low", 0)),
                        close=float(item.get("close", 0)),
                        volume=float(item.get("volume", 0))
                    )
                    klines.append(kline)
                except (ValueError, KeyError) as e:
                    logger.warn(f"Skipping invalid kline data for {symbol}: {str(e)}")
                    continue
            
            logger.info(f"Fetched {len(klines)} kline records for {symbol} from Tiingo API")
            return klines
            
        except requests.RequestException as e:
            logger.error(f"Failed to fetch kline data for {symbol} from Tiingo API: {str(e)}")
            raise MarketSynchronizationError(f"Failed to fetch kline data for {symbol}: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error fetching kline data for {symbol}: {str(e)}")
            raise MarketSynchronizationError(f"Unexpected error: {str(e)}")
    
    def get_fundamental_data(
        self,
        symbol: str,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None
    ) -> List[FundamentalRecordEntity]:
        """
        取得基本面資料
        
        Args:
            symbol: 股票代碼
            start_date: 開始日期（可選）
            end_date: 結束日期（可選）
            
        Returns:
            基本面資料列表
            
        Raises:
            MarketSynchronizationError: 無法取得基本面資料
        """
        try:
            data = self.client.get_fundamentals(symbol.upper(), fmt="json")
            # Tiingo fundamentals 回傳可能較大，依日期篩選（若提供）
            filtered = []
            for item in data:
                try:
                    item_date = datetime.strptime(item["date"], "%Y-%m-%d").date()
                except (KeyError, ValueError):
                    continue
                if start_date and item_date < start_date:
                    continue
                if end_date and item_date > end_date:
                    continue
                filtered.append(item)
            data = filtered if (start_date or end_date) else data
            
            fundamentals = []
            for item in data:
                try:
                    fundamental = FundamentalRecordEntity.create(
                        symbol=symbol.upper(),
                        date=datetime.strptime(item["date"], "%Y-%m-%d").date(),
                        eps=item.get("eps") if item.get("eps") is not None else None,
                        roe=item.get("roe") if item.get("roe") is not None else None,
                        revenue=item.get("revenue") if item.get("revenue") is not None else None
                    )
                    fundamentals.append(fundamental)
                except (ValueError, KeyError) as e:
                    logger.warn(f"Skipping invalid fundamental data for {symbol}: {str(e)}")
                    continue
            
            logger.info(f"Fetched {len(fundamentals)} fundamental records for {symbol} from Tiingo API")
            return fundamentals
            
        except requests.RequestException as e:
            logger.error(f"Failed to fetch fundamental data for {symbol} from Tiingo API: {str(e)}")
            raise MarketSynchronizationError(f"Failed to fetch fundamental data for {symbol}: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error fetching fundamental data for {symbol}: {str(e)}")
            raise MarketSynchronizationError(f"Unexpected error: {str(e)}")
    
    def get_latest_kline(self, symbol: str) -> Optional[KlineDailyEntity]:
        """
        取得最新的 K 線資料
        
        Args:
            symbol: 股票代碼
            
        Returns:
            最新的 K 線實體，如果不存在則回傳 None
            
        Raises:
            MarketSynchronizationError: 無法取得 K 線資料
        """
        try:
            # 取得最近 1 天的資料
            today = date.today()
            klines = self.get_kline_data(symbol, today, today)
            
            if klines:
                return klines[0]
            
            # 如果今天沒有資料，取得最近 30 天的資料並取最後一筆
            from datetime import timedelta
            start_date = today - timedelta(days=30)
            klines = self.get_kline_data(symbol, start_date, today)
            
            if klines:
                return klines[-1]  # 返回最後一筆（最新的）
            
            return None
            
        except MarketSynchronizationError:
            raise
        except Exception as e:
            logger.error(f"Unexpected error fetching latest kline for {symbol}: {str(e)}")
            raise MarketSynchronizationError(f"Unexpected error: {str(e)}")
    
    def get_latest_fundamental(self, symbol: str) -> Optional[FundamentalRecordEntity]:
        """
        取得最新的基本面資料
        
        Args:
            symbol: 股票代碼
            
        Returns:
            最新的基本面實體，如果不存在則回傳 None
            
        Raises:
            MarketSynchronizationError: 無法取得基本面資料
        """
        try:
            # 取得最近 1 年的資料並取最後一筆
            from datetime import timedelta
            end_date = date.today()
            start_date = end_date - timedelta(days=365)
            
            fundamentals = self.get_fundamental_data(symbol, start_date, end_date)
            
            if fundamentals:
                return fundamentals[-1]  # 返回最後一筆（最新的）
            
            return None
            
        except MarketSynchronizationError:
            raise
        except Exception as e:
            logger.error(f"Unexpected error fetching latest fundamental for {symbol}: {str(e)}")
            raise MarketSynchronizationError(f"Unexpected error: {str(e)}")
    
    def get_kline_data_batch(
        self,
        symbols: List[str],
        start_date: date,
        end_date: date
    ) -> List[KlineDailyEntity]:
        """
        批次取得多個股票的 K 線資料
        
        使用 Tiingo 的 get_dataframe 方法批量查詢，提升效率
        
        Args:
            symbols: 股票代碼列表
            start_date: 開始日期
            end_date: 結束日期
            
        Returns:
            K 線資料列表（所有股票的資料合併在一起）
            
        Raises:
            MarketSynchronizationError: 無法取得 K 線資料
        """
        if not symbols:
            return []
        
        try:
            # 轉換為大寫
            symbols_upper = [s.upper() for s in symbols]
            all_klines: List[KlineDailyEntity] = []
            
            # 使用 get_dataframe 批量查詢
            # 注意：Tiingo 的 get_dataframe 在批量查詢時，必須使用 metric_name 參數，一次只能查詢一個指標
            # 需要分別查詢 open, high, low, close, volume 這 5 個指標，然後合併
            
            metrics = ['open', 'high', 'low', 'close', 'volume']
            dataframes = {}
            
            # 定義並發調用函數
            def fetch_metric(metric):
                """獲取單個指標的數據"""
                try:
                    df = self.client.get_dataframe(
                        symbols_upper,
                        frequency='daily',
                        metric_name=metric,
                        startDate=start_date.strftime("%Y-%m-%d"),
                        endDate=end_date.strftime("%Y-%m-%d")
                    )
                    return metric, df
                except Exception as e:
                    logger.warn(f"Failed to fetch metric {metric}: {str(e)}")
                    return metric, None
            
            try:
                # 使用線程池並發調用 5 個指標
                with ThreadPoolExecutor(max_workers=5) as executor:
                    # 提交所有任務
                    future_to_metric = {executor.submit(fetch_metric, metric): metric for metric in metrics}
                    
                    # 收集結果
                    for future in as_completed(future_to_metric):
                        metric, df = future.result()
                        if df is not None:
                            dataframes[metric] = df
                
                # 如果沒有任何數據，返回空列表
                if not dataframes:
                    logger.warn("No dataframes retrieved, falling back to individual queries")
                    raise Exception("No dataframes retrieved")
                
                # 使用第一個非空的 DataFrame 作為基礎來獲取日期索引
                base_df = list(dataframes.values())[0]
                if base_df.empty:
                    logger.info(f"No data returned from Tiingo API for symbols {symbols_upper}")
                    return []
                
                # 解析並合併 DataFrame
                # 每個 DataFrame 的結構：columns = 股票代碼列表, index = 日期
                # 例如：columns = ['AAPL', 'GOOGL', ...]，index = [日期1, 日期2, ...]
                # 一次 API 調用返回 7天 × 100個股票 = 700 個數據點
                
                # 獲取所有日期索引（從第一個 DataFrame）
                all_dates = base_df.index
                
                # 使用 pandas 向量化操作優化：直接遍歷所有日期和股票組合
                # 而不是嵌套循環，這樣效率更高
                for date_idx in all_dates:
                    try:
                        # 解析日期（只解析一次）
                        if isinstance(date_idx, pd.Timestamp):
                            kline_date = date_idx.date()
                        elif hasattr(date_idx, 'date'):
                            kline_date = date_idx.date()
                        else:
                            kline_date = datetime.strptime(str(date_idx).split('T')[0], "%Y-%m-%d").date()
                        
                        # 對這個日期的所有股票一起處理
                        for symbol in symbols_upper:
                            try:
                                # 從各個 DataFrame 中獲取對應的值
                                open_val = 0.0
                                high_val = 0.0
                                low_val = 0.0
                                close_val = 0.0
                                volume_val = 0.0
                                
                                # 批量獲取所有指標的值
                                if 'open' in dataframes and symbol in dataframes['open'].columns:
                                    val = dataframes['open'].loc[date_idx, symbol]
                                    open_val = float(val) if not pd.isna(val) else 0.0
                                if 'high' in dataframes and symbol in dataframes['high'].columns:
                                    val = dataframes['high'].loc[date_idx, symbol]
                                    high_val = float(val) if not pd.isna(val) else 0.0
                                if 'low' in dataframes and symbol in dataframes['low'].columns:
                                    val = dataframes['low'].loc[date_idx, symbol]
                                    low_val = float(val) if not pd.isna(val) else 0.0
                                if 'close' in dataframes and symbol in dataframes['close'].columns:
                                    val = dataframes['close'].loc[date_idx, symbol]
                                    close_val = float(val) if not pd.isna(val) else 0.0
                                if 'volume' in dataframes and symbol in dataframes['volume'].columns:
                                    val = dataframes['volume'].loc[date_idx, symbol]
                                    volume_val = float(val) if not pd.isna(val) else 0.0
                                
                                # 只有當有有效數據時才創建（至少 close 價格應該存在）
                                if close_val > 0:
                                    kline = KlineDailyEntity.create(
                                        symbol=symbol,
                                        date=kline_date,
                                        open=open_val,
                                        high=high_val,
                                        low=low_val,
                                        close=close_val,
                                        volume=volume_val
                                    )
                                    all_klines.append(kline)
                            except (ValueError, KeyError, TypeError) as e:
                                logger.debug(f"Skipping invalid kline data for {symbol} on {date_idx}: {str(e)}")
                                continue
                    except Exception as e:
                        logger.warn(f"Error processing date {date_idx}: {str(e)}")
                        continue
                
                logger.info(f"Fetched {len(all_klines)} kline records for {len(symbols_upper)} symbols from Tiingo API using batch query")
                return all_klines
                
            except Exception as df_error:
                # 如果 get_dataframe 失敗，回退到單個查詢（為了向後兼容和容錯）
                logger.warn(f"Batch query using get_dataframe failed: {str(df_error)}, falling back to individual queries")
                all_klines = []
                for symbol in symbols_upper:
                    try:
                        klines = self.get_kline_data(symbol, start_date, end_date)
                        all_klines.extend(klines)
                    except Exception as e:
                        logger.warn(f"Failed to fetch data for {symbol}: {str(e)}")
                        continue
                return all_klines
                
        except requests.RequestException as e:
            logger.error(f"Failed to fetch batch kline data from Tiingo API: {str(e)}")
            raise MarketSynchronizationError(f"Failed to fetch batch kline data: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error fetching batch kline data: {str(e)}")
            raise MarketSynchronizationError(f"Unexpected error: {str(e)}")




