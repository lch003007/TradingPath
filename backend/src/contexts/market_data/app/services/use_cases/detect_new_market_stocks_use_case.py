"""
detect_new_market_stocks_use_case.py - 檢測新市場股票 Use Case
實作檢測新市場股票的業務邏輯
"""

from src.contexts.market_data.app.dtos.detect_new_market_stocks_dto import (
    DetectNewMarketStocksInputDTO,
    DetectNewMarketStocksOutputDTO
)
from src.contexts.market_data.app.errors import StockInitializationError
from src.contexts.market_data.domain.repositories.stock_repository import StockRepository
from src.contexts.market_data.domain.repositories.market_data_source import MarketDataSource
from src.contexts.market_data.domain.errors import MarketSynchronizationError
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class DetectNewMarketStocksUseCase:
    """
    檢測新市場股票 Use Case
    
    流程：
    1. 從 StockRepository 取得既有 symbol
    2. 從 Tiingo 取得最新 symbol 清單
    3. 比較差集
    4. 回傳新增股票
    
    錯誤：
    - StockInitializationError: 股票檢測失敗
    """
    
    def __init__(
        self,
        stock_repository: StockRepository,
        market_data_source: MarketDataSource
    ):
        """
        初始化 DetectNewMarketStocksUseCase
        
        Args:
            stock_repository: 股票儲存庫
            market_data_source: 市場資料來源
        """
        self.stock_repository = stock_repository
        self.market_data_source = market_data_source
    
    @handle_app_errors
    def execute(self, input_dto: DetectNewMarketStocksInputDTO) -> DetectNewMarketStocksOutputDTO:
        """
        執行檢測新市場股票流程
        
        Args:
            input_dto: 檢測新市場股票輸入 DTO
            
        Returns:
            DetectNewMarketStocksOutputDTO: 檢測新市場股票輸出 DTO
            
        Raises:
            StockInitializationError: 股票檢測失敗
        """
        logger.info("DetectNewMarketStocksUseCase.execute - 開始檢測新市場股票")
        
        try:
            # 1. 從 StockRepository 取得既有 symbol
            existing_stocks = self.stock_repository.find_all(is_active=True)
            existing_symbols = {stock.symbol.upper() for stock in existing_stocks}
            
            logger.info(f"DetectNewMarketStocksUseCase.execute - 本地已有 {len(existing_symbols)} 個股票")
            
            # 2. 從 Tiingo 取得最新 symbol 清單
            snapshot = self.market_data_source.get_available_stocks()
            market_symbols = {symbol.upper() for symbol in snapshot.symbols}
            
            logger.info(f"DetectNewMarketStocksUseCase.execute - 市場上有 {len(market_symbols)} 個股票")
            
            # 3. 比較差集（市場上有但本地沒有的）
            new_symbols = list(market_symbols - existing_symbols)
            
            logger.info(f"DetectNewMarketStocksUseCase.execute - 發現 {len(new_symbols)} 個新股票: {new_symbols}")
            
            return DetectNewMarketStocksOutputDTO(
                new_symbols=new_symbols
            )
            
        except MarketSynchronizationError as e:
            logger.error(f"DetectNewMarketStocksUseCase.execute - MarketSynchronizationError: {str(e)}")
            raise StockInitializationError(f"無法從市場資料來源取得股票清單: {str(e)}")
        except Exception as e:
            logger.error(f"DetectNewMarketStocksUseCase.execute - 未預期的錯誤: {str(e)}")
            raise StockInitializationError(f"檢測新市場股票失敗: {str(e)}")




