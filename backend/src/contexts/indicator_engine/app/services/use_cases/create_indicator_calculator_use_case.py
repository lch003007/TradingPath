"""
create_indicator_calculator_use_case.py - 創建有狀態的指標計算器 Use Case

用於創建一個有狀態的指標計算器實體，適用於回測等需要批量計算指標的場景。
"""

from datetime import date
from typing import Dict, Optional
from src.contexts.indicator_engine.domain.entities.indicator_calculator import IndicatorCalculator
from src.contexts.backtest.domain.services.market_data_service import MarketDataService
from src.contexts.indicator_engine.app.errors import IndicatorCalculationError
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class CreateIndicatorCalculatorUseCase:
    """
    創建有狀態的指標計算器 Use Case
    
    初始化一個指標計算器實體，該實體會：
    1. 一次性獲取日期區間內所有需要的K線數據
    2. 預先計算所有日期的指標值
    3. 提供 get_value(date) 方法快速獲取結果
    """
    
    def __init__(
        self,
        market_data_service: MarketDataService
    ):
        """
        初始化 CreateIndicatorCalculatorUseCase
        
        Args:
            market_data_service: 市場數據服務（用於獲取K線數據）
        """
        self.market_data_service = market_data_service
    
    @handle_app_errors
    def execute(
        self,
        symbol: str,
        indicator_name: str,
        parameters: dict,
        start_date: date,
        end_date: date,
        kline_data_map: Optional[Dict[date, Dict[str, float]]] = None  # 可選的預獲取的 K 線數據（性能優化）
    ) -> IndicatorCalculator:
        """
        創建指標計算器實體
        
        Args:
            symbol: 股票代碼
            indicator_name: 指標名稱（如 "SMA", "EMA", "RSI"）
            parameters: 指標參數（如 {"period": 60}）
            start_date: 開始日期
            end_date: 結束日期
            
        Returns:
            IndicatorCalculator: 有狀態的指標計算器實體
            
        Raises:
            IndicatorCalculationError: 創建失敗
        """
        logger.info(
            f"CreateIndicatorCalculatorUseCase.execute - "
            f"創建指標計算器 symbol={symbol} indicator_name={indicator_name} "
            f"start_date={start_date} end_date={end_date}"
        )
        
        try:
            # 1. 批量獲取日期區間內所有K線數據
            # 如果沒有提供預獲取的數據，則從數據庫查詢
            if kline_data_map is None:
                # 注意：為了計算指標，需要獲取足夠的歷史數據
                # 指標通常只需要往前推 period * 2 筆 K 線即可（例如 SMA60 需要往前推 120 筆）
                # 估算日期範圍：假設一周有 5 個交易日，period * 2 筆需要大約 period * 4 天（考慮假日因素）
                period = int(parameters.get("period", 20))
                
                from datetime import timedelta
                # 往前推 period * 4 天（例如 SMA60：60 * 4 = 240 天，約 48 周，足以覆蓋 120 筆 K 線）
                extended_start_date = start_date - timedelta(days=period * 4)
                
                logger.debug(
                    f"CreateIndicatorCalculatorUseCase.execute - "
                    f"獲取K線數據範圍: {extended_start_date} 到 {end_date}（指標 {indicator_name} period={period} 需要往前推約 {period * 2} 筆 K 線）"
                )
                
                kline_data_map = self.market_data_service.get_kline_fields_batch(
                    symbol=symbol,
                    start_date=extended_start_date,
                    end_date=end_date
                )
                
                if not kline_data_map:
                    raise IndicatorCalculationError(f"無法獲取股票 {symbol} 的K線數據")
                
                logger.debug(
                    f"CreateIndicatorCalculatorUseCase.execute - "
                    f"獲取到 {len(kline_data_map)} 筆K線數據"
                )
            else:
                logger.debug(
                    f"CreateIndicatorCalculatorUseCase.execute - "
                    f"使用預獲取的 K 線數據，共 {len(kline_data_map)} 筆"
                )
            
            # 2. 創建指標計算器實體（會自動預先計算所有日期的指標值）
            calculator = IndicatorCalculator(
                symbol=symbol,
                indicator_name=indicator_name,
                parameters=parameters,
                kline_data_map=kline_data_map,
                start_date=start_date,
                end_date=end_date
            )
            
            logger.info(
                f"CreateIndicatorCalculatorUseCase.execute - "
                f"指標計算器創建成功，預計算了 {len(calculator._values_cache)} 個日期的指標值"
            )
            
            return calculator
            
        except IndicatorCalculationError:
            raise
        except Exception as e:
            logger.error(f"CreateIndicatorCalculatorUseCase.execute - 創建指標計算器失敗: {str(e)}")
            raise IndicatorCalculationError(f"創建指標計算器失敗: {str(e)}")

