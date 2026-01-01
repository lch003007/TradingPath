"""
initialize_stock_list_use_case.py - 初始化股票清單 Use Case
實作初始化股票清單的業務邏輯
"""

import time
from datetime import datetime, date, timedelta
from src.contexts.market_data.app.dtos.initialize_stock_list_dto import (
    InitializeStockListInputDTO,
    InitializeStockListOutputDTO
)
from src.contexts.market_data.app.errors import StockInitializationError
from src.contexts.market_data.domain.repositories.stock_repository import StockRepository
from src.contexts.market_data.domain.repositories.market_data_source import MarketDataSource
from src.contexts.market_data.domain.entities.stock import Stock
from src.contexts.market_data.domain.errors import MarketSynchronizationError
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class InitializeStockListUseCase:
    """
    初始化股票清單 Use Case
    
    流程：
    1. 從 MarketDataSource 取得全部股票清單
    2. 建立 Stock entity
    3. 寫入 StockRepository
    
    錯誤：
    - StockInitializationError: 股票初始化失敗
    """
    
    def __init__(
        self,
        market_data_source: MarketDataSource,
        stock_repository: StockRepository
    ):
        """
        初始化 InitializeStockListUseCase
        
        Args:
            market_data_source: 市場資料來源
            stock_repository: 股票儲存庫
        """
        self.market_data_source = market_data_source
        self.stock_repository = stock_repository
    
    @handle_app_errors
    def execute(self, input_dto: InitializeStockListInputDTO) -> InitializeStockListOutputDTO:
        """
        執行初始化股票清單流程
        
        Args:
            input_dto: 初始化股票清單輸入 DTO
            
        Returns:
            InitializeStockListOutputDTO: 初始化股票清單輸出 DTO
            
        Raises:
            StockInitializationError: 股票初始化失敗
        """
        logger.info("InitializeStockListUseCase.execute - 開始初始化股票清單")
        
        try:
            # 1. 從 MarketDataSource 取得全部股票清單（包含完整 ticker 資料）
            snapshot = self.market_data_source.get_available_stocks()
            ticker_data_list = snapshot.ticker_data
            
            logger.info(f"InitializeStockListUseCase.execute - 取得 {len(ticker_data_list)} 個股票資料")
            
            # 2. 先取得所有已存在的股票，建立 symbol 到 stock 的映射，避免重複查詢
            existing_symbols = set()
            existing_stocks_map = {}  # symbol -> stock 的映射字典
            all_stocks = self.stock_repository.find_all()
            for stock in all_stocks:
                symbol_upper = stock.symbol.upper()
                existing_symbols.add(symbol_upper)
                existing_stocks_map[symbol_upper] = stock
            
            logger.info(f"InitializeStockListUseCase.execute - 資料庫中已有 {len(existing_symbols)} 個股票")
            
            # 3. 檢查已存在股票的 endDate，如果比現在早1個月以上，設為 inactive
            today = date.today()
            one_month_ago = today - timedelta(days=30)
            deactivated_count = 0
            
            for ticker_data in ticker_data_list:
                try:
                    symbol = ticker_data.get("ticker", "").upper()
                    if not symbol or symbol not in existing_symbols:
                        continue
                    
                    # 檢查 endDate
                    end_date_str = ticker_data.get("endDate")
                    if end_date_str:
                        try:
                            # 嘗試解析 endDate
                            end_date = datetime.strptime(end_date_str, "%Y-%m-%d").date()
                            
                            # 判斷 endDate 是否比現在早1個月以上
                            if end_date < one_month_ago:
                                # 使用已查詢到的 stock 資料，避免重複查詢資料庫
                                existing_stock = existing_stocks_map.get(symbol)
                                if existing_stock and existing_stock.is_active:
                                    existing_stock.deactivate()
                                    self.stock_repository.save(existing_stock)
                                    deactivated_count += 1
                                    logger.info(f"InitializeStockListUseCase.execute - 股票 {symbol} 因 endDate ({end_date}) 已超過1個月，設為 inactive")
                        except (ValueError, TypeError) as e:
                            # endDate 格式不正確，跳過
                            logger.debug(f"InitializeStockListUseCase.execute - 股票 {symbol} 的 endDate ({end_date_str}) 格式不正確，跳過")
                            continue
                        
                except Exception as e:
                    logger.error(f"InitializeStockListUseCase.execute - 檢查股票 {symbol} 的 endDate 時發生錯誤: {str(e)}")
                    continue
            
            if deactivated_count > 0:
                logger.info(f"InitializeStockListUseCase.execute - 已將 {deactivated_count} 個股票的 is_active 設為 false")
            
            # 4. 處理每個股票，只對不存在的抓 metadata 取得 name
            total_stocks = 0
            new_symbols_data = []  # 儲存新股票的 ticker_data
            
            # 先收集需要處理的新股票資料
            for ticker_data in ticker_data_list:
                try:
                    symbol = ticker_data.get("ticker", "").upper()
                    if not symbol:
                        continue
                    
                    # 如果已存在，跳過（不記錄，不處理）
                    if symbol in existing_symbols:
                        continue
                    
                    # 只收集新股票的資料
                    new_symbols_data.append(ticker_data)
                    
                except Exception as e:
                    logger.error(f"InitializeStockListUseCase.execute - 處理 ticker 資料時發生錯誤: {str(e)}")
                    continue
            
            logger.info(f"InitializeStockListUseCase.execute - 資料庫中已有 {len(existing_symbols)} 個股票，需要新增 {len(new_symbols_data)} 個股票")
            
            # 5. 只對新股票抓 metadata 取得 name，然後建立 Stock entity
            for ticker_data in new_symbols_data:
                try:
                    symbol = ticker_data.get("ticker", "").upper()
                    if not symbol:
                        continue
                    
                    # 從 ticker_data 取得基本資訊
                    exchange = ticker_data.get("exchange", "UNKNOWN")
                    start_date_str = ticker_data.get("startDate")
                    
                    # 處理 listed_date
                    try:
                        if start_date_str:
                            listed_date = datetime.strptime(start_date_str, "%Y-%m-%d").date()
                        else:
                            listed_date = datetime.strptime("2000-01-01", "%Y-%m-%d").date()
                    except (ValueError, TypeError):
                        listed_date = datetime.strptime("2000-01-01", "%Y-%m-%d").date()
                    
                    # 嘗試抓 metadata 取得 name（只對新股票抓取）
                    name = symbol  # 預設值為 symbol
                    is_active = True  # 預設為 active
                    
                    try:
                        stock_metadata = self.market_data_source.get_stock_info(symbol)
                        if stock_metadata:
                            name = stock_metadata.name
                    except Exception as e:
                        # 如果抓 metadata 失敗，使用預設值並設為 inactive
                        logger.warn(f"InitializeStockListUseCase.execute - 無法取得股票 {symbol} 的 metadata: {str(e)}，使用預設值並設為 inactive")
                        name = symbol
                        is_active = False
                    
                    # 建立 Stock entity
                    stock = Stock.create(
                        symbol=symbol,
                        name=name,
                        listed_date=listed_date,
                        exchange=exchange,
                        is_active=is_active
                    )
                    
                    # 儲存股票
                    self.stock_repository.save(stock)
                    total_stocks += 1
                    status = "active" if is_active else "inactive"
                    logger.info(f"InitializeStockListUseCase.execute - 已新增股票 {symbol} ({name}) - {status}")
                        
                except Exception as e:
                    logger.error(f"InitializeStockListUseCase.execute - 處理股票 {symbol} 時發生錯誤: {str(e)}")
                    # 即使發生錯誤，也嘗試用基本資料建立（避免之後重複抓）
                    try:
                        symbol = ticker_data.get("ticker", "").upper()
                        if symbol:
                            exchange = ticker_data.get("exchange", "UNKNOWN")
                            start_date_str = ticker_data.get("startDate")
                            try:
                                if start_date_str:
                                    listed_date = datetime.strptime(start_date_str, "%Y-%m-%d").date()
                                else:
                                    listed_date = datetime.strptime("2000-01-01", "%Y-%m-%d").date()
                            except (ValueError, TypeError):
                                listed_date = datetime.strptime("2000-01-01", "%Y-%m-%d").date()
                            
                            # 用基本資料建立，設為 inactive
                            stock = Stock.create(
                                symbol=symbol,
                                name=symbol,
                                listed_date=listed_date,
                                exchange=exchange,
                                is_active=False
                            )
                            self.stock_repository.save(stock)
                            total_stocks += 1
                            logger.info(f"InitializeStockListUseCase.execute - 已儲存股票 {symbol} (使用基本資料，inactive)")
                    except Exception as fallback_error:
                        logger.error(f"InitializeStockListUseCase.execute - 無法儲存股票 {symbol} 的基本資料: {str(fallback_error)}")
                    continue
                
                # 每個股票處理完後等待 0.5 秒，避免對 API 造成過大負擔
                time.sleep(0.5)
            
            logger.info(f"InitializeStockListUseCase.execute - 成功初始化 {total_stocks} 個股票")
            
            return InitializeStockListOutputDTO(
                success=True,
                total_stocks=total_stocks
            )
            
        except MarketSynchronizationError as e:
            logger.error(f"InitializeStockListUseCase.execute - MarketSynchronizationError: {str(e)}")
            raise StockInitializationError(f"無法從市場資料來源取得股票清單: {str(e)}")
        except Exception as e:
            logger.error(f"InitializeStockListUseCase.execute - 未預期的錯誤: {str(e)}")
            raise StockInitializationError(f"初始化股票清單失敗: {str(e)}")




