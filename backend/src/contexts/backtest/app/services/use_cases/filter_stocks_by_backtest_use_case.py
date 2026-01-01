"""
filter_stocks_by_backtest_use_case.py - 基於回測結果篩選股票 Use Case
實作基於回測結果篩選符合條件的股票
"""

from typing import List, Optional
from src.contexts.backtest.app.dtos.filter_stocks_by_backtest_dto import (
    FilterStocksByBacktestInputDTO,
    FilterStocksByBacktestOutputDTO,
)
from src.contexts.backtest.app.dtos.execute_stock_pool_backtest_dto import (
    ExecuteStockPoolBacktestInputDTO,
    StockBacktestResultDTO,
)
from src.contexts.backtest.app.errors import BacktestValidationError, BacktestOperationError
from src.contexts.backtest.domain.repositories.backtest_capital_config_repository import BacktestCapitalConfigRepository
from src.contexts.backtest.domain.services.market_data_service import MarketDataService
from src.contexts.backtest.app.services.use_cases.execute_stock_pool_backtest_use_case import ExecuteStockPoolBacktestUseCase
from src.contexts.stock_pool.app.services.use_cases.get_stock_pool_symbols_use_case import GetStockPoolSymbolsUseCase
from src.contexts.stock_pool.app.dtos.get_stock_pool_symbols_dto import GetStockPoolSymbolsInputDTO
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class FilterStocksByBacktestUseCase:
    """
    基於回測結果篩選股票 Use Case
    
    流程：
    1. 根據 filter_all_stocks 參數決定使用股票池還是所有股票
    2. 對每個股票執行回測
    3. 根據篩選條件（年化報酬率、總收益、勝率）篩選符合條件的股票
    4. 返回符合條件的股票代碼列表
    
    錯誤：
    - BacktestValidationError: 回測參數驗證失敗
    - BacktestOperationError: 執行回測操作失敗
    """
    
    def __init__(
        self,
        capital_config_repository: BacktestCapitalConfigRepository,
        market_data_service: MarketDataService,
        execute_stock_pool_backtest_use_case: ExecuteStockPoolBacktestUseCase,
        get_stock_pool_symbols_use_case: GetStockPoolSymbolsUseCase,
    ):
        """
        初始化 FilterStocksByBacktestUseCase
        
        Args:
            capital_config_repository: 資金池配置儲存庫
            market_data_service: 市場資料服務
            execute_stock_pool_backtest_use_case: 執行股票池回測 Use Case
            get_stock_pool_symbols_use_case: 取得股票池 Symbols Use Case
        """
        self.capital_config_repository = capital_config_repository
        self.market_data_service = market_data_service
        self.execute_stock_pool_backtest_use_case = execute_stock_pool_backtest_use_case
        self.get_stock_pool_symbols_use_case = get_stock_pool_symbols_use_case
    
    @handle_app_errors
    def execute(self, input_dto: FilterStocksByBacktestInputDTO, user_id: Optional[int] = None) -> FilterStocksByBacktestOutputDTO:
        """
        執行基於回測結果的股票篩選流程
        
        Args:
            input_dto: 篩選股票輸入 DTO
            user_id: 使用者 ID（當 stock_pool_type 為 'user' 時需要）
            
        Returns:
            FilterStocksByBacktestOutputDTO: 篩選股票輸出 DTO
            
        Raises:
            BacktestValidationError: 回測參數驗證失敗
            BacktestOperationError: 執行回測操作失敗
        """
        logger.info(f"FilterStocksByBacktestUseCase.execute - 開始篩選股票 use_exchanges={input_dto.use_exchanges} strategy_id={input_dto.strategy_id}")
        
        try:
            # 驗證日期範圍
            if input_dto.start_date > input_dto.end_date:
                raise BacktestValidationError(f"開始日期 ({input_dto.start_date}) 不能大於結束日期 ({input_dto.end_date})")
            
            # 驗證篩選條件至少有一個
            if input_dto.min_annualized_return is None and input_dto.min_total_return is None and input_dto.min_win_rate is None:
                raise BacktestValidationError("至少需要提供一個篩選條件（min_annualized_return、min_total_return 或 min_win_rate）")
            
            # 1. 根據 use_exchanges 決定使用交易所或股票池取得股票列表
            symbols: List[str] = []
            
            if input_dto.use_exchanges:
                # 使用交易所選項
                if not input_dto.exchanges or len(input_dto.exchanges) == 0:
                    # 如果未提供 exchanges，使用預設值
                    input_dto.exchanges = ['NASDAQ', 'NYSE']
                
                logger.info(f"FilterStocksByBacktestUseCase.execute - 使用交易所 {input_dto.exchanges} 進行篩選")
                symbols = self.market_data_service.get_universe_by_exchanges(input_dto.exchanges)
                logger.info(f"FilterStocksByBacktestUseCase.execute - 取得 {len(symbols)} 個股票")
            else:
                # 使用股票池選項
                if not input_dto.stock_pool_id:
                    raise BacktestValidationError("當 use_exchanges=False 時，必須提供 stock_pool_id")
                if not input_dto.stock_pool_type:
                    raise BacktestValidationError("當 use_exchanges=False 時，必須提供 stock_pool_type")
                
                logger.info(f"FilterStocksByBacktestUseCase.execute - 使用股票池 stock_pool_id={input_dto.stock_pool_id} stock_pool_type={input_dto.stock_pool_type} 進行篩選")
                stock_pool_input = GetStockPoolSymbolsInputDTO(
                    pool_id=input_dto.stock_pool_id,
                    pool_type=input_dto.stock_pool_type
                )
                # 如果使用 user 類型的股票池，需要傳入 user_id 進行驗證
                stock_pool_result = self.get_stock_pool_symbols_use_case.execute(
                    stock_pool_input,
                    user_id=user_id if input_dto.stock_pool_type == "user" else None
                )
                symbols = stock_pool_result.symbols
                logger.info(f"FilterStocksByBacktestUseCase.execute - 取得 {len(symbols)} 個股票")
            
            if not symbols:
                logger.warn("FilterStocksByBacktestUseCase.execute - 股票列表為空")
                return FilterStocksByBacktestOutputDTO(success=True, filtered_symbols=[])
            
            # 2. 取得資金池配置
            capital_config = self.capital_config_repository.find_by_id(input_dto.capital_config_id, include_deleted=False)
            if not capital_config:
                raise BacktestOperationError(f"找不到資金池配置: {input_dto.capital_config_id}")
            
            initial_capital = float(capital_config.initial_capital)
            if initial_capital <= 0:
                raise BacktestValidationError("初始資金必須大於 0")
            
            logger.info(f"FilterStocksByBacktestUseCase.execute - 取得初始資金: {initial_capital}")
            
            # 3. 執行回測（使用優化的批量方法）
            backtest_results = self.execute_stock_pool_backtest_use_case.execute_with_symbols(
                symbols=symbols,
                strategy_id=input_dto.strategy_id,
                initial_capital=initial_capital,
                start_date=input_dto.start_date,
                end_date=input_dto.end_date,
                use_integer_shares=input_dto.use_integer_shares,
            )
            
            logger.info(f"FilterStocksByBacktestUseCase.execute - 完成回測，共 {len(backtest_results)} 個結果")
            
            # 4. 根據篩選條件篩選股票
            filtered_symbols: List[str] = []
            
            for result in backtest_results:
                # 檢查是否滿足所有篩選條件
                meets_criteria = True
                
                if input_dto.min_annualized_return is not None:
                    if result.annualized_return < input_dto.min_annualized_return:
                        meets_criteria = False
                
                if input_dto.min_total_return is not None:
                    if result.total_return < input_dto.min_total_return:
                        meets_criteria = False
                
                if input_dto.min_win_rate is not None:
                    if result.win_rate < input_dto.min_win_rate:
                        meets_criteria = False
                
                if meets_criteria:
                    filtered_symbols.append(result.symbol)
            
            logger.info(f"FilterStocksByBacktestUseCase.execute - 篩選完成，符合條件的股票: {len(filtered_symbols)} 個")
            
            return FilterStocksByBacktestOutputDTO(
                success=True,
                filtered_symbols=filtered_symbols
            )
            
        except (BacktestValidationError, BacktestOperationError):
            raise
        except Exception as e:
            logger.error(f"FilterStocksByBacktestUseCase.execute - 未預期的錯誤: {str(e)}")
            raise BacktestOperationError(f"篩選股票失敗: {str(e)}")

