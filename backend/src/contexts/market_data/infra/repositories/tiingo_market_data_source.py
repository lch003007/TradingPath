"""
tiingo_market_data_source.py - Tiingo Market Data Source 實作
使用 Tiingo API 實作 MarketDataSource 介面
"""

import requests
from datetime import date, datetime
from typing import List, Optional

from src.contexts.market_data.domain.entities.stock import Stock as StockEntity
from src.contexts.market_data.domain.entities.kline_daily import KlineDaily as KlineDailyEntity
from src.contexts.market_data.domain.entities.fundamental_record import FundamentalRecord as FundamentalRecordEntity
from src.contexts.market_data.domain.entities.value_objects import MarketStockSnapshot
from src.contexts.market_data.domain.repositories.market_data_source import MarketDataSource
from src.contexts.market_data.domain.errors import MarketSynchronizationError
from src.core.logger.logger import logger


class TiingoMarketDataSource(MarketDataSource):
    """
    Tiingo Market Data Source 實作
    
    使用 Tiingo API 取得市場資料
    實作 MarketDataSource 介面
    """
    
    def __init__(
        self,
        base_url: str = "https://api.tiingo.com",
        token: str = "5d819d8d710e773a0a29226ed61a63a26ed84a4b"
    ):
        """
        初始化 Tiingo Market Data Source
        
        Args:
            base_url: Tiingo API 基礎 URL
            token: Tiingo API Token
        """
        self.base_url = base_url.rstrip('/')
        self.token = token
        self.headers = {
            "Content-Type": "application/json",
            "Authorization": f"Token {self.token}"
        }
    
    def get_available_stocks(self) -> MarketStockSnapshot:
        """
        取得可用的股票清單快照
        
        Returns:
            市場股票清單快照
            
        Raises:
            MarketSynchronizationError: 無法取得股票清單
        """
        try:
            # Tiingo API: 取得所有可用的 tickers
            url = f"{self.base_url}/tiingo/daily"
            response = requests.get(url, headers=self.headers, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            symbols = [item.get("ticker", "") for item in data if item.get("ticker")]
            
            if not symbols:
                raise MarketSynchronizationError("No stocks available from Tiingo API")
            
            snapshot = MarketStockSnapshot(
                symbols=symbols,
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
            url = f"{self.base_url}/tiingo/daily/{symbol.upper()}"
            response = requests.get(url, headers=self.headers, timeout=30)
            
            if response.status_code == 404:
                logger.info(f"Stock {symbol} not found in Tiingo API")
                return None
            
            response.raise_for_status()
            data = response.json()
            
            # 從 Tiingo API 回應建立 Stock 實體
            stock = StockEntity.create(
                symbol=data.get("ticker", symbol.upper()),
                name=data.get("name", symbol.upper()),
                listed_date=datetime.strptime(data.get("startDate", "2000-01-01"), "%Y-%m-%d").date(),
                exchange=data.get("exchange", "UNKNOWN"),
                is_active=True
            )
            
            logger.info(f"Fetched stock info for {symbol} from Tiingo API")
            return stock
            
        except requests.RequestException as e:
            logger.error(f"Failed to fetch stock info for {symbol} from Tiingo API: {str(e)}")
            raise MarketSynchronizationError(f"Failed to fetch stock info for {symbol}: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error fetching stock info for {symbol}: {str(e)}")
            raise MarketSynchronizationError(f"Unexpected error: {str(e)}")
    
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
            url = f"{self.base_url}/tiingo/daily/{symbol.upper()}/prices"
            params = {
                "startDate": start_date.strftime("%Y-%m-%d"),
                "endDate": end_date.strftime("%Y-%m-%d"),
                "format": "json"
            }
            
            response = requests.get(url, headers=self.headers, params=params, timeout=30)
            response.raise_for_status()
            
            data = response.json()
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
            url = f"{self.base_url}/tiingo/fundamentals/{symbol.upper()}/daily"
            params = {}
            
            if start_date:
                params["startDate"] = start_date.strftime("%Y-%m-%d")
            if end_date:
                params["endDate"] = end_date.strftime("%Y-%m-%d")
            
            response = requests.get(url, headers=self.headers, params=params, timeout=30)
            
            if response.status_code == 404:
                logger.info(f"Fundamental data for {symbol} not found in Tiingo API")
                return []
            
            response.raise_for_status()
            data = response.json()
            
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




