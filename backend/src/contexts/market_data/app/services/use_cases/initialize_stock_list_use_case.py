"""
initialize_stock_list_use_case.py - 初始化股票清單 Use Case
實作初始化股票清單的業務邏輯
"""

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
            # 1. 從 MarketDataSource 取得全部股票清單
            snapshot = self.market_data_source.get_available_stocks()
            symbols = snapshot.symbols
            
            logger.info(f"InitializeStockListUseCase.execute - 取得 {len(symbols)} 個股票代碼")
            
            # 2. 對每個股票代碼，建立 Stock entity 並寫入 Repository
            total_stocks = 0
            for symbol in symbols:
                try:
                    # 取得股票資訊
                    stock_info = self.market_data_source.get_stock_info(symbol)
                    
                    if stock_info:
                        # 檢查是否已存在
                        existing_stock = self.stock_repository.find_by_symbol(symbol)
                        if existing_stock:
                            logger.info(f"InitializeStockListUseCase.execute - 股票 {symbol} 已存在，跳過")
                            continue
                        
                        # 儲存股票
                        self.stock_repository.save(stock_info)
                        total_stocks += 1
                        logger.info(f"InitializeStockListUseCase.execute - 已儲存股票 {symbol}")
                    else:
                        logger.warn(f"InitializeStockListUseCase.execute - 無法取得股票 {symbol} 的資訊")
                        
                except Exception as e:
                    logger.error(f"InitializeStockListUseCase.execute - 處理股票 {symbol} 時發生錯誤: {str(e)}")
                    # 繼續處理下一個股票，不中斷整個流程
                    continue
            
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




