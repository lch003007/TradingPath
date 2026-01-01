"""
execute_stock_pool_backtest_use_case.py - 執行股票池回測 Use Case
實作對股票池中每個股票進行獨立回測的業務邏輯
"""

from datetime import date, timedelta
from typing import List, Dict, Optional, Any
from decimal import Decimal
import os
import multiprocessing
from concurrent.futures import ProcessPoolExecutor, as_completed

from src.contexts.backtest.app.dtos.execute_stock_pool_backtest_dto import (
    ExecuteStockPoolBacktestInputDTO,
    ExecuteStockPoolBacktestOutputDTO,
    StockBacktestResultDTO,
    TradeRecordDTO,
)
from src.contexts.backtest.app.errors import BacktestValidationError, BacktestOperationError
from src.contexts.backtest.domain.repositories.backtest_capital_config_repository import BacktestCapitalConfigRepository
from src.contexts.backtest.domain.services.market_data_service import MarketDataService
from src.contexts.stock_pool.app.services.use_cases.get_stock_pool_symbols_use_case import GetStockPoolSymbolsUseCase
from src.contexts.stock_pool.app.dtos.get_stock_pool_symbols_dto import GetStockPoolSymbolsInputDTO
from src.contexts.strategy_language.app.services.use_cases.get_required_indicators_use_case import GetRequiredIndicatorsUseCase
from src.contexts.strategy_language.app.services.use_cases.evaluate_strategy_v2_use_case import EvaluateStrategyV2UseCase
from src.contexts.strategy_language.app.dtos.strategy_v2_dto import (
    GetRequiredIndicatorsInputDTO,
    EvaluateStrategyInputDTO,
)
from src.contexts.indicator_engine.app.services.use_cases.calculate_technical_indicator_use_case import CalculateTechnicalIndicatorUseCase
from src.contexts.indicator_engine.app.services.use_cases.create_indicator_calculator_use_case import CreateIndicatorCalculatorUseCase
from src.contexts.indicator_engine.app.dtos.calculate_technical_indicator_dto import CalculateTechnicalIndicatorInputDTO
from src.contexts.indicator_engine.app.errors import IndicatorCalculationError
from src.contexts.indicator_engine.domain.entities.indicator_calculator import IndicatorCalculator
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors

# 用於多進程並行處理的輔助函數（必須在類外部定義，才能被 pickle 序列化）
def _backtest_single_stock_worker_wrapper(symbol_data: Dict[str, Any]) -> Optional[StockBacktestResultDTO]:
    """
    在子進程中執行單個股票的回測（用於多進程並行處理）
    
    Args:
        args: 包含所有必要參數的元組：
            (symbol, strategy_id, initial_capital, start_date, end_date, required_indicators_dict,
             use_integer_shares, kline_data_map, kline_data_map_full, strategy_entity_dict,
             condition_groups_cache_dict, conditions_cache_dict, expression_ast_cache_dict,
             condition_group_postfix_cache_dict, required_indicators_list)
    
    Returns:
        StockBacktestResultDTO 或 None（如果失敗）
    """
    try:
        # 解包參數
        (symbol, strategy_id, initial_capital, start_date, end_date, required_indicators_dict,
         use_integer_shares, kline_data_map, kline_data_map_full, strategy_entity_dict,
         condition_groups_cache_dict, conditions_cache_dict, expression_ast_cache_dict,
         condition_group_postfix_cache_dict, required_indicators_list) = args
        
        # 在子進程中重新初始化必要的依賴（因為不能序列化原始對象）
        from src.contexts.backtest.infra.adapters.market_data_adapter import MarketDataAdapter
        from src.contexts.indicator_engine.app.services.use_cases.create_indicator_calculator_use_case import CreateIndicatorCalculatorUseCase
        from src.contexts.strategy_language.app.services.use_cases.evaluate_strategy_v2_use_case import EvaluateStrategyV2UseCase
        from src.contexts.strategy_language.app.services.use_cases.get_required_indicators_use_case import GetRequiredIndicatorsUseCase
        from src.contexts.strategy_language.app.dtos.strategy_v2_dto import GetRequiredIndicatorsOutputDTO
        
        # 創建市場數據服務
        market_data_service = MarketDataAdapter()
        create_indicator_calculator_use_case = CreateIndicatorCalculatorUseCase(market_data_service)
        evaluate_strategy_use_case = EvaluateStrategyV2UseCase.__new__(EvaluateStrategyV2UseCase)
        # 注意：evaluate_strategy_use_case 需要 repository，但在子進程中我們使用緩存，所以不需要實際初始化
        
        # 重建 required_indicators 對象
        required_indicators = GetRequiredIndicatorsOutputDTO(
            indicators=required_indicators_list,
            bar_fields=required_indicators_dict.get("bar_fields", []),
            trade_fields=required_indicators_dict.get("trade_fields", [])
        )
        
        # 重新創建 ExecuteStockPoolBacktestUseCase 實例以使用其方法
        # 但實際上，我們只需要直接調用邏輯，所以我們在這裡直接實現回測邏輯
        # 為了簡化，我們將使用一個臨時實例來調用 _backtest_single_stock
        
        # 由於依賴關係複雜，我們在這裡直接實現簡化版本的邏輯
        # 實際使用時，可以將完整的 _backtest_single_stock 邏輯提取為獨立函數
        
        # 簡化實現：由於依賴複雜，暫時返回 None，實際使用順序處理
        # 完整的並行實現需要重構代碼結構，將 _backtest_single_stock 提取為純函數
        logger.warn(f"_backtest_single_stock_worker_wrapper - 並行處理需要進一步實現")
        return None
        
    except Exception as e:
        symbol = symbol_data.get("symbol", "unknown") if isinstance(symbol_data, dict) else "unknown"
        logger.error(f"_backtest_single_stock_worker_wrapper - 處理 {symbol} 失敗: {str(e)}")
        return None


class ExecuteStockPoolBacktestUseCase:
    """
    執行股票池回測 Use Case
    
    流程：
    1. 從資金池配置取得初始資金
    2. 從股票池取得股票列表
    3. 取得策略需要的指標列表
    4. 對每個股票進行獨立回測：
       - 從開始日期到結束日期，每天評估策略
       - 執行買賣交易，管理 trade.cash 和 trade.position_size
       - 記錄每次交易
    5. 計算每個股票的統計結果（年化報酬率、最大虧損、最大收益、勝率、總收益）
    
    錯誤：
    - BacktestValidationError: 回測參數驗證失敗
    - BacktestOperationError: 執行回測操作失敗
    """
    
    def __init__(
        self,
        capital_config_repository: BacktestCapitalConfigRepository,
        market_data_service: MarketDataService,
        get_stock_pool_symbols_use_case: GetStockPoolSymbolsUseCase,
        get_required_indicators_use_case: GetRequiredIndicatorsUseCase,
        evaluate_strategy_use_case: EvaluateStrategyV2UseCase,
        calculate_indicator_use_case: CalculateTechnicalIndicatorUseCase,
    ):
        """
        初始化 ExecuteStockPoolBacktestUseCase
        
        Args:
            capital_config_repository: 資金池配置儲存庫
            market_data_service: 市場資料服務
            get_stock_pool_symbols_use_case: 取得股票池 Symbols Use Case
            get_required_indicators_use_case: 取得策略所需指標 Use Case
            evaluate_strategy_use_case: 評估策略 Use Case
            calculate_indicator_use_case: 計算技術指標 Use Case
        """
        self.capital_config_repository = capital_config_repository
        self.market_data_service = market_data_service
        self.get_stock_pool_symbols_use_case = get_stock_pool_symbols_use_case
        self.get_required_indicators_use_case = get_required_indicators_use_case
        self.evaluate_strategy_use_case = evaluate_strategy_use_case
        self.calculate_indicator_use_case = calculate_indicator_use_case
        
        # 創建有狀態的指標計算器 Use Case（用於回測性能優化）
        self.create_indicator_calculator_use_case = CreateIndicatorCalculatorUseCase(market_data_service)
    
    @handle_app_errors
    def execute(self, input_dto: ExecuteStockPoolBacktestInputDTO, user_id: Optional[int] = None) -> ExecuteStockPoolBacktestOutputDTO:
        """
        執行股票池回測流程
        
        Args:
            input_dto: 執行股票池回測輸入 DTO
            user_id: 使用者 ID（當 stock_pool_type 為 'user' 時需要，用於驗證股票池權限）
            
        Returns:
            ExecuteStockPoolBacktestOutputDTO: 執行股票池回測輸出 DTO
            
        Raises:
            BacktestValidationError: 回測參數驗證失敗
            BacktestOperationError: 執行回測操作失敗
        """
        logger.info(f"ExecuteStockPoolBacktestUseCase.execute - 開始執行股票池回測 capital_config_id={input_dto.capital_config_id} stock_pool_id={input_dto.stock_pool_id} strategy_id={input_dto.strategy_id}")
        
        try:
            # 驗證日期範圍
            if input_dto.start_date > input_dto.end_date:
                raise BacktestValidationError(f"開始日期 ({input_dto.start_date}) 不能大於結束日期 ({input_dto.end_date})")
            
            # 1. 取得資金池配置
            capital_config = self.capital_config_repository.find_by_id(input_dto.capital_config_id, include_deleted=False)
            if not capital_config:
                raise BacktestOperationError(f"找不到資金池配置: {input_dto.capital_config_id}")
            
            initial_capital = float(capital_config.initial_capital)
            if initial_capital <= 0:
                raise BacktestValidationError("初始資金必須大於 0")
            
            logger.info(f"ExecuteStockPoolBacktestUseCase.execute - 取得初始資金: {initial_capital}")
            
            # 2. 取得股票列表
            stock_pool_input = GetStockPoolSymbolsInputDTO(
                pool_id=input_dto.stock_pool_id,
                pool_type=input_dto.stock_pool_type
            )
            # 如果使用 user 類型的股票池，需要傳入 user_id 進行驗證
            stock_pool_result = self.get_stock_pool_symbols_use_case.execute(stock_pool_input, user_id=user_id if input_dto.stock_pool_type == "user" else None)
            symbols = stock_pool_result.symbols
            
            if not symbols:
                logger.warn("ExecuteStockPoolBacktestUseCase.execute - 股票池為空")
                return ExecuteStockPoolBacktestOutputDTO(
                    success=True,
                    initial_capital=initial_capital,
                    results=[]
                )
            
            logger.info(f"ExecuteStockPoolBacktestUseCase.execute - 取得 {len(symbols)} 個股票: {symbols}")
            
            # 3. 取得策略需要的指標
            required_indicators_input = GetRequiredIndicatorsInputDTO(strategy_id=input_dto.strategy_id)
            required_indicators = self.get_required_indicators_use_case.execute(required_indicators_input)
            
            logger.info(f"ExecuteStockPoolBacktestUseCase.execute - 策略需要指標: {required_indicators.indicators}")
            
            # 性能優化：查詢策略實體一次，避免每個股票每次評估策略時重複查詢
            from src.contexts.strategy_language.domain.repositories.strategy_repository import StrategyRepository
            from src.contexts.strategy_language.infra.repositories.strategy_repository_impl import SqlStrategyRepository
            strategy_repository: StrategyRepository = SqlStrategyRepository()
            strategy_entity = strategy_repository.find_by_id(input_dto.strategy_id)
            if not strategy_entity:
                raise BacktestOperationError(f"找不到策略: {input_dto.strategy_id}")
            logger.info(f"ExecuteStockPoolBacktestUseCase.execute - 已預查詢策略實體 strategy_id={input_dto.strategy_id}")
            
            # 性能優化：預查詢所有需要的條件組和條件，並預編譯表達式 AST 和條件組後綴表達式
            from src.contexts.strategy_language.domain.repositories.condition_group_repository import ConditionGroupRepository
            from src.contexts.strategy_language.domain.repositories.condition_repository_v2 import ConditionRepositoryV2
            from src.contexts.strategy_language.infra.repositories.condition_group_repository_impl import SqlConditionGroupRepository
            from src.contexts.strategy_language.infra.repositories.condition_repository_v2_impl import SqlConditionRepositoryV2
            import re
            import ast
            from src.contexts.strategy_language.app.services.use_cases.evaluate_strategy_v2_use_case import _compile_logic_to_postfix
            
            condition_group_repository: ConditionGroupRepository = SqlConditionGroupRepository()
            condition_repository: ConditionRepositoryV2 = SqlConditionRepositoryV2()
            
            # 收集所有需要的條件組 ID
            condition_group_ids = set()
            if strategy_entity.buy_condition_group_id:
                condition_group_ids.add(strategy_entity.buy_condition_group_id)
            if strategy_entity.sell_condition_group_id:
                condition_group_ids.add(strategy_entity.sell_condition_group_id)
            
            # 預查詢所有條件組
            condition_groups_cache: Dict[int, Any] = {}
            for group_id in condition_group_ids:
                group = condition_group_repository.find_by_id(group_id)
                if group:
                    condition_groups_cache[group_id] = group
            
            # 收集所有需要的條件 ID（從條件組的 logic 中解析）
            condition_ids = set()
            for group_id, group in condition_groups_cache.items():
                if group and group.conditions_logic:
                    ids = [int(x) for x in re.findall(r"(\d+)", group.conditions_logic)]
                    condition_ids.update(ids)
            
            # 預查詢所有條件
            conditions_cache: Dict[int, Any] = {}
            for condition_id in condition_ids:
                condition = condition_repository.find_by_id(condition_id)
                if condition:
                    conditions_cache[condition_id] = condition
            
            # 預編譯所有條件的表達式 AST
            expression_ast_cache: Dict[str, Any] = {}
            for condition_id, condition in conditions_cache.items():
                try:
                    if condition.left_expression not in expression_ast_cache:
                        expression_ast_cache[condition.left_expression] = ast.parse(condition.left_expression, mode="eval")
                    if condition.right_expression not in expression_ast_cache:
                        expression_ast_cache[condition.right_expression] = ast.parse(condition.right_expression, mode="eval")
                except Exception as e:
                    logger.warn(f"ExecuteStockPoolBacktestUseCase.execute - 預編譯條件 {condition_id} 的表達式失敗: {e}")
            
            # 預編譯所有條件組的後綴表達式
            condition_group_postfix_cache: Dict[int, List[str]] = {}
            for group_id, group in condition_groups_cache.items():
                try:
                    if group and group.conditions_logic:
                        condition_group_postfix_cache[group_id] = _compile_logic_to_postfix(group.conditions_logic)
                except Exception as e:
                    logger.warn(f"ExecuteStockPoolBacktestUseCase.execute - 預編譯條件組 {group_id} 的邏輯表達式失敗: {e}")
            
            logger.info(f"ExecuteStockPoolBacktestUseCase.execute - 預查詢了 {len(condition_groups_cache)} 個條件組和 {len(conditions_cache)} 個條件，預編譯了 {len(expression_ast_cache)} 個表達式和 {len(condition_group_postfix_cache)} 個條件組邏輯")
            
            # 4. 對每個股票進行回測
            results: List[StockBacktestResultDTO] = []
            
            for symbol in symbols:
                try:
                    logger.info(f"ExecuteStockPoolBacktestUseCase.execute - 開始回測股票 {symbol}")
                    stock_result = self._backtest_single_stock(
                        symbol=symbol,
                        strategy_id=input_dto.strategy_id,
                        initial_capital=initial_capital,
                        start_date=input_dto.start_date,
                        end_date=input_dto.end_date,
                        required_indicators=required_indicators,
                        use_integer_shares=input_dto.use_integer_shares,
                        strategy_entity=strategy_entity,  # 傳入預查詢的策略實體（性能優化）
                        condition_groups_cache=condition_groups_cache,  # 傳入預查詢的條件組緩存（性能優化）
                        conditions_cache=conditions_cache,  # 傳入預查詢的條件緩存（性能優化）
                        expression_ast_cache=expression_ast_cache,  # 傳入預編譯的表達式 AST 緩存（性能優化）
                        condition_group_postfix_cache=condition_group_postfix_cache,  # 傳入預編譯的條件組後綴表達式緩存（性能優化）
                    )
                    results.append(stock_result)
                    logger.info(f"ExecuteStockPoolBacktestUseCase.execute - 完成回測股票 {symbol}, 總收益: {stock_result.total_return:.2%}")
                except Exception as e:
                    logger.error(f"ExecuteStockPoolBacktestUseCase.execute - 回測股票 {symbol} 失敗: {str(e)}")
                    # 繼續處理下一個股票
                    continue
            
            logger.info(f"ExecuteStockPoolBacktestUseCase.execute - 完成所有股票回測，共 {len(results)} 個結果")
            
            return ExecuteStockPoolBacktestOutputDTO(
                success=True,
                initial_capital=initial_capital,
                results=results
            )
            
        except (BacktestValidationError, BacktestOperationError):
            raise
        except Exception as e:
            logger.error(f"ExecuteStockPoolBacktestUseCase.execute - 未預期的錯誤: {str(e)}")
            raise BacktestOperationError(f"執行股票池回測失敗: {str(e)}")
    
    def execute_with_symbols(
        self,
        symbols: List[str],
        strategy_id: int,
        initial_capital: float,
        start_date: date,
        end_date: date,
        use_integer_shares: bool = True,
        parallel_workers: Optional[int] = None,  # 並行處理的工作進程數（None 表示不使用並行處理）
    ) -> List[StockBacktestResultDTO]:
        """
        對指定的股票列表執行回測
        
        Args:
            symbols: 股票代碼列表
            strategy_id: 策略 ID
            initial_capital: 初始資金
            start_date: 開始日期
            end_date: 結束日期
            use_integer_shares: 是否使用整數股數
            parallel_workers: 並行處理的工作進程數（None 表示不使用並行處理，使用 CPU 核心數表示啟用並行處理）
            
        Returns:
            List[StockBacktestResultDTO]: 回測結果列表
        """
        logger.info(f"ExecuteStockPoolBacktestUseCase.execute_with_symbols - 開始對 {len(symbols)} 個股票執行回測")
        
        # 取得策略需要的指標
        required_indicators_input = GetRequiredIndicatorsInputDTO(strategy_id=strategy_id)
        required_indicators = self.get_required_indicators_use_case.execute(required_indicators_input)
        logger.info(f"ExecuteStockPoolBacktestUseCase.execute_with_symbols - 策略需要指標: {required_indicators.indicators}")
        
        # 性能優化：查詢策略實體一次，避免每個股票每次評估策略時重複查詢
        from src.contexts.strategy_language.domain.repositories.strategy_repository import StrategyRepository
        from src.contexts.strategy_language.infra.repositories.strategy_repository_impl import SqlStrategyRepository
        strategy_repository: StrategyRepository = SqlStrategyRepository()
        strategy_entity = strategy_repository.find_by_id(strategy_id)
        if not strategy_entity:
            raise BacktestOperationError(f"找不到策略: {strategy_id}")
        
        # 性能優化：預查詢所有需要的條件組和條件，避免重複查詢數據庫
        from src.contexts.strategy_language.domain.repositories.condition_group_repository import ConditionGroupRepository
        from src.contexts.strategy_language.domain.repositories.condition_repository_v2 import ConditionRepositoryV2
        from src.contexts.strategy_language.infra.repositories.condition_group_repository_impl import SqlConditionGroupRepository
        from src.contexts.strategy_language.infra.repositories.condition_repository_v2_impl import SqlConditionRepositoryV2
        import re
        
        condition_group_repository: ConditionGroupRepository = SqlConditionGroupRepository()
        condition_repository: ConditionRepositoryV2 = SqlConditionRepositoryV2()
        
        # 收集所有需要的條件組 ID
        condition_group_ids = set()
        if strategy_entity.buy_condition_group_id:
            condition_group_ids.add(strategy_entity.buy_condition_group_id)
        if strategy_entity.sell_condition_group_id:
            condition_group_ids.add(strategy_entity.sell_condition_group_id)
        
        # 預查詢所有條件組
        condition_groups_cache: Dict[int, Any] = {}
        for group_id in condition_group_ids:
            group = condition_group_repository.find_by_id(group_id)
            if group:
                condition_groups_cache[group_id] = group
        
        # 收集所有需要的條件 ID（從條件組的 logic 中解析）
        condition_ids = set()
        for group_id, group in condition_groups_cache.items():
            if group and group.conditions_logic:
                ids = [int(x) for x in re.findall(r"(\d+)", group.conditions_logic)]
                condition_ids.update(ids)
        
        # 預查詢所有條件
        conditions_cache: Dict[int, Any] = {}
        for condition_id in condition_ids:
            condition = condition_repository.find_by_id(condition_id)
            if condition:
                conditions_cache[condition_id] = condition
        
        # 性能優化：預編譯表達式 AST 和條件組後綴表達式
        import ast
        from src.contexts.strategy_language.app.services.use_cases.evaluate_strategy_v2_use_case import _compile_logic_to_postfix
        
        # 預編譯所有條件的表達式 AST
        expression_ast_cache: Dict[str, Any] = {}
        for condition_id, condition in conditions_cache.items():
            try:
                # 預編譯左表達式
                if condition.left_expression not in expression_ast_cache:
                    expression_ast_cache[condition.left_expression] = ast.parse(condition.left_expression, mode="eval")
                # 預編譯右表達式
                if condition.right_expression not in expression_ast_cache:
                    expression_ast_cache[condition.right_expression] = ast.parse(condition.right_expression, mode="eval")
            except Exception as e:
                logger.warn(f"ExecuteStockPoolBacktestUseCase.execute_with_symbols - 預編譯條件 {condition_id} 的表達式失敗: {e}")
        
        # 預編譯所有條件組的後綴表達式
        condition_group_postfix_cache: Dict[int, List[str]] = {}
        for group_id, group in condition_groups_cache.items():
            try:
                if group and group.conditions_logic:
                    condition_group_postfix_cache[group_id] = _compile_logic_to_postfix(group.conditions_logic)
            except Exception as e:
                logger.warn(f"ExecuteStockPoolBacktestUseCase.execute_with_symbols - 預編譯條件組 {group_id} 的邏輯表達式失敗: {e}")
        
        logger.info(f"ExecuteStockPoolBacktestUseCase.execute_with_symbols - 預查詢了 {len(condition_groups_cache)} 個條件組和 {len(conditions_cache)} 個條件，預編譯了 {len(expression_ast_cache)} 個表達式和 {len(condition_group_postfix_cache)} 個條件組邏輯")
        
        # 優化：一次性批量獲取所有股票的 K 線數據（包括指標計算需要的歷史數據）
        # 計算指標需要往前推的日期範圍（根據需要的指標中最大的 period）
        max_period = 0
        for ind_name in required_indicators.indicators:
            try:
                ind_name_parsed, params = self._parse_indicator_name(ind_name)
                period = int(params.get("period", 20))
                max_period = max(max_period, period)
            except:
                pass
        
        # 如果沒有指標，使用默認值 60
        if max_period == 0:
            max_period = 60
        
        # 往前推 period * 4 天以獲取足夠的歷史數據用於指標計算
        from datetime import timedelta
        extended_start_date = start_date - timedelta(days=max_period * 4)
        
        logger.info(f"ExecuteStockPoolBacktestUseCase.execute_with_symbols - 批次獲取 {len(symbols)} 個股票的 K 線數據（從 {extended_start_date} 到 {end_date}）...")
        kline_data_map_multi = self.market_data_service.get_kline_fields_batch_multi_symbols(
            symbols=symbols,
            start_date=extended_start_date,  # 使用擴展的開始日期以包含指標計算所需的歷史數據
            end_date=end_date
        )
        total_records = sum(len(data) for data in kline_data_map_multi.values())
        logger.info(f"ExecuteStockPoolBacktestUseCase.execute_with_symbols - 共獲取 {total_records} 筆 K 線數據")
        
        # 篩選有足夠歷史數據的股票（過濾剛上市或數據不足的股票）
        # 判斷標準：
        # 1. 如果最早日期在 start_date 之後，說明數據不足（剛上市），直接篩掉
        # 2. 如果最早日期在 start_date 之前，但差距超過 15 天，說明數據不夠（考慮節假日），也篩掉
        valid_symbols: List[str] = []
        filtered_out_symbols: List[str] = []
        
        from datetime import timedelta
        max_allowed_gap_days = 15  # 允許的最大日期差距（考慮節假日）
        
        for symbol in symbols:
            symbol_kline_data = kline_data_map_multi.get(symbol, {})
            if not symbol_kline_data:
                # 沒有數據，直接篩掉
                filtered_out_symbols.append(symbol)
                logger.debug(f"ExecuteStockPoolBacktestUseCase.execute_with_symbols - 股票 {symbol} 沒有 K 線數據")
                continue
            
            # 找出該股票最早的有效日期
            sorted_dates = sorted(symbol_kline_data.keys())
            if not sorted_dates:
                filtered_out_symbols.append(symbol)
                logger.debug(f"ExecuteStockPoolBacktestUseCase.execute_with_symbols - 股票 {symbol} 沒有有效的日期數據")
                continue
            
            earliest_date = sorted_dates[0]
            
            # 檢查：如果最早日期在 start_date + 15 天之後，說明數據不足（剛上市），應該篩掉
            # 注意：由於我們只查詢了 start_date 到 end_date 的數據，所以 earliest_date >= start_date
            # 如果 earliest_date <= start_date + 15 天，可能是 start_date 是假日造成的，應該保留
            # 如果 earliest_date > start_date + 15 天，說明該股票在 start_date 之後太久才有數據（剛上市），應該篩掉
            allowed_latest_date = start_date + timedelta(days=max_allowed_gap_days)
            
            if earliest_date > allowed_latest_date:
                filtered_out_symbols.append(symbol)
                gap_days = (earliest_date - start_date).days
                logger.debug(f"ExecuteStockPoolBacktestUseCase.execute_with_symbols - 股票 {symbol} 數據不足，最早日期 {earliest_date} 在 start_date {start_date} 之後 {gap_days} 天（超過允許的 {max_allowed_gap_days} 天）")
            else:
                # earliest_date <= start_date + 15 天，保留（可能是假日造成的正常情況）
                valid_symbols.append(symbol)
        
        if filtered_out_symbols:
            logger.info(f"ExecuteStockPoolBacktestUseCase.execute_with_symbols - 篩選結果：篩掉 {len(filtered_out_symbols)} 個股票（數據不足）：{', '.join(filtered_out_symbols[:20])}{'...' if len(filtered_out_symbols) > 20 else ''}")
        
        logger.info(f"ExecuteStockPoolBacktestUseCase.execute_with_symbols - 篩選結果：剩餘 {len(valid_symbols)} 個股票可用於回測")
        
        # 如果沒有有效股票，直接返回空結果
        if not valid_symbols:
            logger.warn("ExecuteStockPoolBacktestUseCase.execute_with_symbols - 所有股票都被篩掉，沒有足夠的歷史數據")
            return []
        
        # 只保留有效股票的 K 線數據
        kline_data_map_multi = {symbol: kline_data_map_multi[symbol] for symbol in valid_symbols if symbol in kline_data_map_multi}
        
        # 對每個有效股票進行回測（支持並行處理）
        results: List[StockBacktestResultDTO] = []
        total_symbols = len(valid_symbols)
        processed_count = 0
        
        # 決定是否使用並行處理
        use_parallel = parallel_workers is not None and parallel_workers > 0
        if use_parallel:
            # 確定工作進程數（如果為 None，使用 CPU 核心數）
            num_workers = parallel_workers if parallel_workers else multiprocessing.cpu_count()
            logger.info(f"ExecuteStockPoolBacktestUseCase.execute_with_symbols - 使用並行處理，工作進程數: {num_workers}")
            
            # 注意：由於依賴複雜，當前版本暫時不使用真正的並行處理
            # 這裡保留接口以便未來實現
            # 實際並行處理需要重構代碼，將 _backtest_single_stock 提取為純函數
            logger.warn(f"ExecuteStockPoolBacktestUseCase.execute_with_symbols - 並行處理尚未完全實現，使用順序處理")
            use_parallel = False
        
        if use_parallel:
            # 並行處理（未來實現）
            # TODO: 實現真正的並行處理
            pass
        else:
            # 順序處理（當前實現）
            for idx, symbol in enumerate(valid_symbols, start=1):
                try:
                    logger.debug(f"ExecuteStockPoolBacktestUseCase.execute_with_symbols - 開始回測股票 {symbol} ({idx}/{total_symbols})")
                    # 從批量獲取的數據中取得該股票的完整 K 線數據（包含歷史數據，用於指標計算）
                    symbol_kline_data_full = kline_data_map_multi.get(symbol, {})
                    # 用於回測循環的 K 線數據（只包含 start_date 到 end_date）
                    symbol_kline_data = {d: v for d, v in symbol_kline_data_full.items() if start_date <= d <= end_date}
                    stock_result = self._backtest_single_stock(
                        symbol=symbol,
                        strategy_id=strategy_id,
                        initial_capital=initial_capital,
                        start_date=start_date,
                        end_date=end_date,
                        required_indicators=required_indicators,
                        use_integer_shares=use_integer_shares,
                        kline_data_map=symbol_kline_data,  # 傳入預獲取的 K 線數據（僅回測日期範圍）
                        kline_data_map_full=symbol_kline_data_full,  # 傳入完整的 K 線數據（包含歷史數據，用於指標計算）
                        strategy_entity=strategy_entity,  # 傳入預查詢的策略實體（性能優化）
                        condition_groups_cache=condition_groups_cache,  # 傳入預查詢的條件組緩存（性能優化）
                        conditions_cache=conditions_cache,  # 傳入預查詢的條件緩存（性能優化）
                        expression_ast_cache=expression_ast_cache,  # 傳入預編譯的表達式 AST 緩存（性能優化）
                        condition_group_postfix_cache=condition_group_postfix_cache,  # 傳入預編譯的條件組後綴表達式緩存（性能優化）
                    )
                    results.append(stock_result)
                    processed_count += 1
                    logger.debug(f"ExecuteStockPoolBacktestUseCase.execute_with_symbols - 完成回測股票 {symbol}, 總收益: {stock_result.total_return:.2f}%")
                    
                    # 每處理完 100 隻股票打印一次進度
                    if processed_count % 100 == 0:
                        logger.info(f"ExecuteStockPoolBacktestUseCase.execute_with_symbols - 進度: {processed_count}/{total_symbols} ({processed_count * 100 / total_symbols:.1f}%)")
                        
                except Exception as e:
                    logger.error(f"ExecuteStockPoolBacktestUseCase.execute_with_symbols - 回測股票 {symbol} 失敗: {str(e)}")
                    # 繼續處理下一個股票
                    continue
        
        logger.info(f"ExecuteStockPoolBacktestUseCase.execute_with_symbols - 完成所有股票回測，共 {len(results)} 個結果")
        return results
    
    def _backtest_single_stock(
        self,
        symbol: str,
        strategy_id: int,
        initial_capital: float,
        start_date: date,
        end_date: date,
        required_indicators: any,  # GetRequiredIndicatorsOutputDTO
        use_integer_shares: bool = True,
        kline_data_map: Optional[Dict[date, Dict[str, float]]] = None,  # 預獲取的 K 線數據（優化用，僅回測日期範圍）
        kline_data_map_full: Optional[Dict[date, Dict[str, float]]] = None,  # 完整的 K 線數據（包含歷史數據，用於指標計算）
        strategy_entity=None,  # 預查詢的策略實體（性能優化，避免重複查詢）
        condition_groups_cache: Optional[Dict[int, Any]] = None,  # 預查詢的條件組緩存（性能優化）
        conditions_cache: Optional[Dict[int, Any]] = None,  # 預查詢的條件緩存（性能優化）
        expression_ast_cache: Optional[Dict[str, Any]] = None,  # 預編譯的表達式 AST 緩存（性能優化）
        condition_group_postfix_cache: Optional[Dict[int, List[str]]] = None,  # 預編譯的條件組後綴表達式緩存（性能優化）
    ) -> StockBacktestResultDTO:
        """
        對單一股票進行回測
        
        Returns:
            StockBacktestResultDTO: 股票回測結果
        """
        logger.info(f"_backtest_single_stock - 開始回測 {symbol}, 日期範圍: {start_date} 到 {end_date}")
        
        # 創建有狀態的指標計算器（性能優化：一次性獲取所有K線數據並預先計算所有指標值）
        indicator_calculators: Dict[str, IndicatorCalculator] = {}
        for ind_name in required_indicators.indicators:
            try:
                # 解析指標名稱和參數
                ind_name_parsed, params = self._parse_indicator_name(ind_name)
                
                # 創建指標計算器（使用預獲取的完整K線數據，避免重複查詢數據庫）
                calculator_kline_data = kline_data_map_full if kline_data_map_full else kline_data_map
                calculator = self.create_indicator_calculator_use_case.execute(
                    symbol=symbol,
                    indicator_name=ind_name_parsed,
                    parameters=params,
                    start_date=start_date,
                    end_date=end_date,
                    kline_data_map=calculator_kline_data  # 傳入預獲取的完整 K 線數據（包含歷史數據）
                )
                indicator_calculators[ind_name] = calculator
                logger.debug(f"_backtest_single_stock - 創建指標計算器 {ind_name}，預計算了 {len(calculator._values_cache)} 個日期")
            except Exception as e:
                logger.warn(f"_backtest_single_stock - 創建指標計算器 {ind_name} 失敗: {e}")
                continue
        
        # 批次獲取所有 K 線數據（用於 bar 數據）
        # 如果已經傳入預獲取的 K 線數據，則使用它（優化：避免重複查詢）
        if kline_data_map is None:
            logger.info(f"_backtest_single_stock - 批次獲取 {symbol} 的 K 線數據...")
            kline_data_map = self.market_data_service.get_kline_fields_batch(symbol, start_date, end_date)
            logger.info(f"_backtest_single_stock - {symbol} 共獲取 {len(kline_data_map)} 筆 K 線數據")
        else:
            logger.debug(f"_backtest_single_stock - 使用預獲取的 {symbol} K 線數據，共 {len(kline_data_map)} 筆")
        
        # 初始化交易狀態
        trade_cash = initial_capital  # 可用現金
        trade_position_size = 0.0  # 持倉數量
        trade_last_price: Optional[float] = None  # 上次交易價格（用於策略評估）
        buy_price: Optional[float] = None  # 買入價格（用於計算盈虧）
        
        # 交易記錄
        trade_records: List[TradeRecordDTO] = []
        
        # 用於計算統計的數據
        equity_history: List[float] = []  # 每日市值（現金 + 持倉市值）
        annual_equity: Dict[int, float] = {}  # 每年底的市值（用於計算年化報酬率）
        
        current_date = start_date
        date_count = 0
        processed_count = 0
        
        while current_date <= end_date:
            date_count += 1
            try:
                # 從批次獲取的數據中取得當天的 K 線數據（如果存在）
                kline_fields = kline_data_map.get(current_date)
                if not kline_fields:
                    # 無 K 線數據（假日或無資料），跳過
                    current_date += timedelta(days=1)
                    continue
                
                processed_count += 1
                
                bar = {
                    "open": float(kline_fields.get("open", 0)),
                    "high": float(kline_fields.get("high", 0)),
                    "low": float(kline_fields.get("low", 0)),
                    "close": float(kline_fields.get("close", 0)),
                    "volume": float(kline_fields.get("volume", 0)),
                }
                
                # 取得策略需要的指標（從預先計算的指標計算器中獲取，O(1) 查找）
                indicators: Dict[str, float] = {}
                for ind_name in required_indicators.indicators:
                    if ind_name in indicator_calculators:
                        calculator = indicator_calculators[ind_name]
                        indicator_value = calculator.get_value(current_date)
                        if indicator_value is not None:
                            indicators[ind_name] = indicator_value
                        else:
                            logger.warn(f"指標 {ind_name} 在日期 {current_date} 沒有值")
                    else:
                        logger.warn(f"指標計算器 {ind_name} 不存在")
                
                # 評估策略（傳入預查詢的策略實體，避免重複查詢）
                # 注意：trade_position_size 和 trade_last_price 始終傳遞值（即使是 0 或 None），由評估邏輯處理
                evaluate_input = EvaluateStrategyInputDTO(
                    strategy_id=strategy_id,
                    bar=bar,
                    indicators=indicators,
                    trade_last_price=trade_last_price,  # 可能是 None（初始狀態）
                    trade_position_size=trade_position_size,  # 始終傳遞值（初始為 0.0）
                )
                evaluate_result = self.evaluate_strategy_use_case.execute(
                    evaluate_input, 
                    strategy=strategy_entity,
                    condition_groups_cache=condition_groups_cache,  # 傳入預查詢的條件組緩存（性能優化）
                    conditions_cache=conditions_cache,  # 傳入預查詢的條件緩存（性能優化）
                    expression_ast_cache=expression_ast_cache,  # 傳入預編譯的表達式 AST 緩存（性能優化）
                    condition_group_postfix_cache=condition_group_postfix_cache  # 傳入預編譯的條件組後綴表達式緩存（性能優化）
                )
                
                decision = evaluate_result.decision
                
                # 執行交易（使用次日的開盤價，因為今天close判定條件，下一根K的open執行）
                execution_date = current_date + timedelta(days=1)
                if execution_date <= end_date:
                    # 從批次獲取的數據中取得執行日的 K 線數據
                    exec_kline = kline_data_map.get(execution_date)
                    if exec_kline:
                        exec_price = float(exec_kline.get("open", 0))  # 使用開盤價執行交易
                        
                        if decision == "BUY" and trade_position_size == 0 and trade_cash > 0:
                            # 買入：all in
                            if use_integer_shares:
                                # 使用整數股數，向下取整
                                quantity_float = trade_cash / exec_price
                                quantity = int(quantity_float)  # 向下取整為整數
                                if quantity > 0:  # 確保至少能買1股
                                    cost = exec_price * quantity
                                    trade_cash -= cost  # 扣除實際購買成本
                                    trade_position_size = float(quantity)
                                    trade_last_price = exec_price  # 更新交易價格（用於策略評估）
                                    buy_price = exec_price  # 記錄買入價格（用於計算盈虧）
                                    
                                    trade_records.append(TradeRecordDTO(
                                        trade_date=execution_date,
                                        action="BUY",
                                        price=exec_price,
                                        quantity=float(quantity),
                                        profit_loss=None,
                                        indicators=indicators.copy()  # 記錄當日所有指標值
                                    ))
                                    logger.debug(f"BUY {symbol} qty={quantity} price={exec_price:.2f} date={execution_date}")
                            else:
                                # 實際 all in，可能有小數股數
                                quantity = trade_cash / exec_price
                                cost = exec_price * quantity
                                trade_cash = 0.0  # 全部用完
                                trade_position_size = quantity
                                trade_last_price = exec_price  # 更新交易價格（用於策略評估）
                                buy_price = exec_price  # 記錄買入價格（用於計算盈虧）
                                
                                trade_records.append(TradeRecordDTO(
                                    trade_date=execution_date,
                                    action="BUY",
                                    price=exec_price,
                                    quantity=quantity,
                                    profit_loss=None,
                                    indicators=indicators.copy()  # 記錄當日所有指標值
                                ))
                                logger.debug(f"BUY {symbol} qty={quantity:.4f} price={exec_price:.2f} date={execution_date}")
                        
                        elif decision == "SELL" and trade_position_size > 0:
                            # 賣出：全部賣出
                            if use_integer_shares:
                                quantity = int(trade_position_size)  # 向下取整為整數
                            else:
                                quantity = trade_position_size  # 使用實際數量（可能有小數）
                            
                            if quantity > 0:
                                proceeds = exec_price * quantity
                                trade_cash += proceeds
                                
                                # 計算盈虧百分比（基於買入價格）
                                profit_loss_pct = None
                                if buy_price and buy_price > 0:
                                    # 計算百分比：(賣出價 - 買入價) / 買入價
                                    profit_loss_pct = (exec_price - buy_price) / buy_price
                                
                                trade_records.append(TradeRecordDTO(
                                    trade_date=execution_date,
                                    action="SELL",
                                    price=exec_price,
                                    quantity=float(quantity),
                                    profit_loss=profit_loss_pct,
                                    indicators=indicators.copy()  # 記錄當日所有指標值
                                ))
                                
                                trade_position_size = 0.0
                                trade_last_price = exec_price  # 更新交易價格（用於策略評估）
                                buy_price = None  # 清空買入價格
                                
                                logger.debug(f"SELL {symbol} qty={quantity} price={exec_price:.2f} profit_loss_pct={profit_loss_pct*100 if profit_loss_pct else None:.2f}% date={execution_date}")
                
                # 計算當日市值（現金 + 持倉市值）
                current_price = bar["close"]
                position_value = trade_position_size * current_price if trade_position_size > 0 else 0.0
                current_equity = trade_cash + position_value
                equity_history.append(current_equity)
                
                # 調試日誌：如果 equity 異常大，記錄詳細信息
                if current_equity > initial_capital * 100:  # 超過初始資金的 100 倍
                    logger.warn(f"_backtest_single_stock - {symbol} 日期 {current_date} 市值異常: "
                              f"trade_cash={trade_cash:.2f}, position_size={trade_position_size:.4f}, "
                              f"current_price={current_price:.2f}, position_value={position_value:.2f}, "
                              f"current_equity={current_equity:.2f}, initial_capital={initial_capital:.2f}")
                
                # 記錄每年底的市值（使用最後一個交易日的市值）
                # 如果當前日期是該年的最後一天，或者下一個交易日會跨年，則記錄
                next_date = current_date + timedelta(days=1)
                if next_date.year > current_date.year:
                    annual_equity[current_date.year] = current_equity
                
                current_date += timedelta(days=1)
                
            except Exception as e:
                logger.warn(f"處理日期 {current_date} 失敗: {e}")
                current_date += timedelta(days=1)
                continue
        
        # 計算統計結果
        logger.info(f"_backtest_single_stock - {symbol} 回測完成，日期範圍內共 {date_count} 個日期，實際處理 {processed_count} 個交易日，交易記錄數: {len(trade_records)}, 市值記錄數: {len(equity_history)}")
        final_equity = equity_history[-1] if equity_history else initial_capital
        
        # 調試日誌：記錄初始和最終資金（使用 INFO 級別以便診斷問題）
        logger.info(f"_backtest_single_stock - {symbol} 初始資金: {initial_capital:.2f}, 最終市值: {final_equity:.2f}")
        if len(equity_history) > 0:
            logger.info(f"_backtest_single_stock - {symbol} 市值變化: 起始={equity_history[0]:.2f}, 最高={max(equity_history):.2f}, 最低={min(equity_history):.2f}, 最終={equity_history[-1]:.2f}")
        
        # 總收益（小數形式，例如 0.15 表示 15%）
        total_return_decimal = (final_equity - initial_capital) / initial_capital if initial_capital > 0 else 0.0
        
        # 調試日誌：記錄總收益（小數形式）和詳細計算過程
        logger.info(f"_backtest_single_stock - {symbol} 總收益計算: final_equity={final_equity:.2f}, initial_capital={initial_capital:.2f}, total_return_decimal={total_return_decimal:.6f}")
        logger.info(f"_backtest_single_stock - {symbol} 總收益（小數形式）: {total_return_decimal:.6f}, 總收益（百分比）: {total_return_decimal * 100:.2f}%")
        
        # 如果 total_return_decimal > 1.0（即超過100%），檢查是否是計算錯誤
        if total_return_decimal > 100.0:  # 超過 10000%
            logger.error(f"_backtest_single_stock - {symbol} 總收益異常高！請檢查計算邏輯。final_equity={final_equity:.2f}, initial_capital={initial_capital:.2f}, total_return_decimal={total_return_decimal:.6f}")
        
        # 如果總收益異常高，記錄更多細節
        if total_return_decimal > 10.0:  # 超過 1000%
            logger.warn(f"_backtest_single_stock - {symbol} 總收益異常高！初始資金: {initial_capital:.2f}, 最終市值: {final_equity:.2f}, 總收益: {total_return_decimal * 100:.2f}%")
            if trade_records:
                logger.warn(f"_backtest_single_stock - {symbol} 交易記錄數: {len(trade_records)}")
                # 記錄前幾個和後幾個交易記錄
                for i, record in enumerate(trade_records[:5]):
                    logger.warn(f"_backtest_single_stock - {symbol} 交易 {i+1}: {record.action} {record.quantity:.4f} @ {record.price:.2f} on {record.trade_date}")
                if len(trade_records) > 5:
                    logger.warn(f"_backtest_single_stock - {symbol} ... (還有 {len(trade_records) - 5} 筆交易)")
                    for i, record in enumerate(trade_records[-5:], start=len(trade_records)-4):
                        logger.warn(f"_backtest_single_stock - {symbol} 交易 {i}: {record.action} {record.quantity:.4f} @ {record.price:.2f} on {record.trade_date}")
        
        # 年化報酬率（如果有年度結算數據則使用，否則根據總收益和天數計算）
        if annual_equity:
            annualized_return_decimal = self._calculate_annualized_return(initial_capital, annual_equity, start_date, end_date)
        else:
            # 根據總收益和天數計算年化報酬率
            day_span = (end_date - start_date).days
            if day_span > 0 and initial_capital > 0:
                # 年化報酬率公式：(1 + 總收益率) ^ (365 / 天數) - 1
                # 但是，如果 day_span 太小（例如 < 30 天），年化報酬率會異常放大，需要限制
                # 對於短期的回測，年化報酬率應該謹慎解釋，這裡設置最小天數為 30 天
                if day_span < 30:
                    logger.warn(f"_backtest_single_stock - {symbol} 回測天數過短 ({day_span} 天)，年化報酬率可能不準確，使用總收益率代替")
                    annualized_return_decimal = total_return_decimal  # 對於短期回測，直接使用總收益率
                else:
                    annualized_return_decimal = (1 + total_return_decimal) ** (365.0 / day_span) - 1
            else:
                annualized_return_decimal = 0.0
        
        # 調試日誌：記錄年化報酬率（小數形式）
        logger.debug(f"_backtest_single_stock - {symbol} 年化報酬率（小數形式）: {annualized_return_decimal}, 年化報酬率（百分比）: {annualized_return_decimal * 100:.2f}%")
        
        # 最大收益和最大虧損（從交易記錄計算，返回百分比）
        max_profit_pct, max_loss_pct = self._calculate_max_profit_loss(trade_records)
        
        # 勝率（盈利交易數 / 總交易數，返回小數形式）
        win_rate_decimal = self._calculate_win_rate(trade_records)
        
        # 轉換為百分比形式並保留2位小數
        # 所有"率"相關的字段都轉換為百分比（乘以100），保留2位小數
        # 限制年化報酬率的最大值，避免異常值（例如：短期回測導致的異常放大）
        # 如果年化報酬率超過 1000%（10倍），則認為異常，使用總收益率代替
        if annualized_return_decimal > 10.0:  # 1000%
            logger.warn(f"_backtest_single_stock - {symbol} 年化報酬率異常高 ({annualized_return_decimal * 100:.2f}%)，使用總收益率代替")
            annualized_return = round(total_return_decimal * 100, 2)
        else:
            annualized_return = round(annualized_return_decimal * 100, 2)
        
        # 檢查 total_return_decimal 是否已經是百分比形式（如果是，則不需要再乘以 100）
        # 如果 total_return_decimal > 1.0，可能是已經百分比化了（例如 750.21 表示 75021%）
        # 但根據計算邏輯，total_return_decimal 應該是 0-1 之間的小數（例如 0.15 表示 15%）
        # 如果值 > 10.0，可能是計算錯誤，先記錄警告
        if total_return_decimal > 10.0:
            logger.warn(f"_backtest_single_stock - {symbol} total_return_decimal 異常大: {total_return_decimal}, 可能計算錯誤")
        
        total_return = round(total_return_decimal * 100, 2)
        max_profit = round(max_profit_pct * 100, 2) if max_profit_pct is not None and max_profit_pct != 0.0 else 0.0
        max_loss = round(max_loss_pct * 100, 2) if max_loss_pct is not None and max_loss_pct != 0.0 else 0.0
        win_rate = round(win_rate_decimal * 100, 2)
        
        # 轉換 trade_records 中的 profit_loss 為百分比形式（乘以100，保留2位小數）
        converted_trade_records = []
        for record in trade_records:
            if record.profit_loss is not None:
                # profit_loss 原本是小數形式（例如 0.15），轉換為百分比（15.00）
                profit_loss_pct = round(record.profit_loss * 100, 2)
            else:
                profit_loss_pct = None
            
            converted_trade_records.append(TradeRecordDTO(
                trade_date=record.trade_date,
                action=record.action,
                price=record.price,
                quantity=record.quantity,
                profit_loss=profit_loss_pct,
                indicators=record.indicators  # 保留指標數據
            ))
        
        return StockBacktestResultDTO(
            symbol=symbol,
            annualized_return=annualized_return,
            total_return=total_return,
            max_profit=max_profit,
            max_loss=max_loss,
            win_rate=win_rate,
            trade_records=converted_trade_records
        )
    
    def _parse_indicator_name(self, ind_name: str) -> tuple:
        """
        解析指標名稱和參數
        
        例如：
        - "SMA60" -> ("SMA", {"period": 60})
        - "EMA20" -> ("EMA", {"period": 20})
        - "RSI14" -> ("RSI", {"period": 14})
        - "MACD12_26_9" -> ("MACD", {"fast": 12, "slow": 26, "signal": 9})
        """
        import re
        
        # 移除可能的點或下劃線分隔符
        parts = re.split(r"[\._]", ind_name.upper())
        name = parts[0]
        
        if name in ("SMA", "EMA", "RSI"):
            period = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 14
            return name, {"period": period}
        elif name == "MACD":
            if len(parts) >= 4:
                fast, slow, signal = int(parts[1]), int(parts[2]), int(parts[3])
            else:
                fast, slow, signal = 12, 26, 9
            return name, {"fast": fast, "slow": slow, "signal": signal}
        else:
            return name, {}
    
    def _calculate_annualized_return(
        self,
        initial_capital: float,
        annual_equity: Dict[int, float],
        start_date: date,
        end_date: date
    ) -> float:
        """
        計算年化報酬率
        
        如果沒有年度結算數據，則根據總收益和天數計算年化報酬率
        如果有年度結算數據，使用每年結算的市值計算
        """
        day_span = (end_date - start_date).days
        if day_span <= 0:
            return 0.0
        
        if annual_equity:
            # 使用年度結算數據計算
            sorted_years = sorted(annual_equity.keys())
            if not sorted_years:
                return 0.0
            
            # 計算複合年化報酬率：(1 + 總報酬率) ^ (1 / 年數) - 1
            final_equity = annual_equity[sorted_years[-1]]
            if initial_capital > 0:
                total_return_rate = (final_equity - initial_capital) / initial_capital
                num_years = (sorted_years[-1] - start_date.year + 1) if sorted_years else 1
                if num_years > 0:
                    annualized_return = (1 + total_return_rate) ** (1.0 / num_years) - 1
                    return annualized_return
            
            return 0.0
        else:
            # 沒有年度結算數據，需要從 equity_history 計算
            # 這裡暫時返回 0，因為需要從外部傳入 final_equity
            # 實際使用時會通過其他方式計算
            return 0.0
    
    def _calculate_max_profit_loss(self, trade_records: List[TradeRecordDTO]) -> tuple:
        """
        計算最大收益和最大虧損
        
        Returns:
            (max_profit, max_loss)
        """
        if not trade_records:
            return 0.0, 0.0
        
        profits = []
        losses = []
        
        for record in trade_records:
            if record.profit_loss is not None:
                if record.profit_loss > 0:
                    profits.append(record.profit_loss)
                else:
                    losses.append(record.profit_loss)
        
        max_profit = max(profits) if profits else 0.0
        max_loss = min(losses) if losses else 0.0
        
        return max_profit, max_loss
    
    def _calculate_win_rate(self, trade_records: List[TradeRecordDTO]) -> float:
        """
        計算勝率（盈利交易數 / 總交易數，僅計算 SELL 交易）
        """
        sell_records = [r for r in trade_records if r.action == "SELL" and r.profit_loss is not None]
        
        if not sell_records:
            return 0.0
        
        winning_trades = [r for r in sell_records if r.profit_loss > 0]
        return len(winning_trades) / len(sell_records) if sell_records else 0.0

