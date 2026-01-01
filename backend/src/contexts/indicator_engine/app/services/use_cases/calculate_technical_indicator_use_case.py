"""
calculate_technical_indicator_use_case.py - 計算技術指標 Use Case
實作計算技術指標的業務邏輯
"""

import hashlib
import json
from datetime import datetime
from src.contexts.indicator_engine.app.dtos.calculate_technical_indicator_dto import (
    CalculateTechnicalIndicatorInputDTO,
    CalculateTechnicalIndicatorOutputDTO
)
from src.contexts.indicator_engine.app.errors import IndicatorCalculationError
from src.contexts.indicator_engine.domain.repositories.indicator_repository import IndicatorRepository
from src.contexts.indicator_engine.domain.repositories.indicator_cache_repository import IndicatorCacheRepository
from src.contexts.indicator_engine.domain.entities.technical_indicator import TechnicalIndicator
from src.contexts.indicator_engine.domain.entities.value_objects import IndicatorCacheKey
from src.contexts.indicator_engine.domain.errors import IndicatorCalculationError as DomainIndicatorCalculationError
from src.contexts.market_data.domain.repositories.kline_repository import KlineRepository
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class CalculateTechnicalIndicatorUseCase:
    """
    計算技術指標 Use Case
    
    流程：
    1. 接收 symbol、date、indicatorName、parameters
    2. 查詢 IndicatorCacheRepository 是否已有快取
    3. 若無：取得 K 線資料並計算技術指標
    4. 保存至 IndicatorRepository 與 Cache
    5. 回傳計算結果
    
    錯誤：
    - IndicatorCalculationError: 技術指標計算失敗
    """
    
    def __init__(
        self,
        indicator_repository: IndicatorRepository,
        indicator_cache_repository: IndicatorCacheRepository,
        kline_repository: KlineRepository
    ):
        """
        初始化 CalculateTechnicalIndicatorUseCase
        
        Args:
            indicator_repository: 技術指標儲存庫
            indicator_cache_repository: 技術指標快取儲存庫
            kline_repository: K 線儲存庫（用於取得計算所需的 K 線資料）
        """
        self.indicator_repository = indicator_repository
        self.indicator_cache_repository = indicator_cache_repository
        self.kline_repository = kline_repository
    
    def _generate_params_hash(self, parameters: dict) -> str:
        """
        生成參數 hash
        
        Args:
            parameters: 指標參數字典
            
        Returns:
            參數 hash 字串
        """
        # 將參數字典轉換為排序後的 JSON 字串，確保相同參數生成相同的 hash
        sorted_params = json.dumps(parameters, sort_keys=True)
        return hashlib.md5(sorted_params.encode()).hexdigest()
    
    def _calculate_indicator(
        self,
        indicator_name: str,
        parameters: dict,
        kline_data: list
    ) -> float:
        """
        計算技術指標值
        
        Args:
            indicator_name: 指標名稱
            parameters: 指標參數
            kline_data: K 線資料列表
            
        Returns:
            指標計算結果值
            
        Raises:
            IndicatorCalculationError: 計算失敗
        """
        try:
            indicator_name_upper = indicator_name.upper()
            
            if indicator_name_upper == "SMA":
                # 簡單移動平均線（使用 K 線數量計算，不是天數）
                period = int(parameters.get("period", 20))  # period 表示 K 線筆數
                if len(kline_data) < period:
                    raise IndicatorCalculationError(
                        f"計算 SMA 需要至少 {period} 筆 K 線資料，但只有 {len(kline_data)} 筆"
                    )
                
                # 取最近 period 筆 K 線的收盤價（使用 K 線數量，不是天數）
                closes = [kline.close for kline in kline_data[-period:]]
                return sum(closes) / len(closes)
            
            elif indicator_name_upper == "EMA":
                # 指數移動平均線（使用 K 線數量計算，不是天數）
                period = int(parameters.get("period", 20))  # period 表示 K 線筆數
                alpha = parameters.get("alpha", 2.0 / (period + 1))
                
                if len(kline_data) < period:
                    raise IndicatorCalculationError(
                        f"計算 EMA 需要至少 {period} 筆 K 線資料，但只有 {len(kline_data)} 筆"
                    )
                
                # 簡化版 EMA 計算（使用最近 period 筆 K 線資料，不是天數）
                closes = [kline.close for kline in kline_data[-period:]]
                ema = closes[0]
                for close in closes[1:]:
                    ema = alpha * close + (1 - alpha) * ema
                return ema
            
            elif indicator_name_upper == "RSI":
                # 相對強弱指標（使用 RMA/Wilder's Smoothing）
                period = int(parameters.get("period", 14))  # period 表示 K 線筆數
                if len(kline_data) < period + 1:
                    raise IndicatorCalculationError(
                        f"計算 RSI 需要至少 {period + 1} 筆 K 線資料，但只有 {len(kline_data)} 筆"
                    )
                
                # 計算價格變化（需要 period + 1 筆資料）
                closes = [kline.close for kline in kline_data[-period-1:]]
                changes = []
                for i in range(1, len(closes)):
                    change = closes[i] - closes[i-1]
                    changes.append(change)
                
                # 計算初始平均收益和平均損失（使用前 period 個變化值的簡單平均）
                initial_gains = []
                initial_losses = []
                for change in changes[:period]:
                    if change > 0:
                        initial_gains.append(change)
                        initial_losses.append(0.0)
                    else:
                        initial_gains.append(0.0)
                        initial_losses.append(abs(change))
                
                # 第一個 RMA 值 = 簡單平均
                rma_gain = sum(initial_gains) / period
                rma_loss = sum(initial_losses) / period
                
                # 使用 RMA 方法平滑後續的收益和損失
                # RMA formula: RMA = ((period - 1) * previous_RMA + current_value) / period
                for i in range(period, len(changes)):
                    current_change = changes[i]
                    if current_change > 0:
                        current_gain = current_change
                        current_loss = 0.0
                    else:
                        current_gain = 0.0
                        current_loss = abs(current_change)
                    
                    # 更新 RMA
                    rma_gain = ((period - 1) * rma_gain + current_gain) / period
                    rma_loss = ((period - 1) * rma_loss + current_loss) / period
                
                # 計算 RSI
                if rma_loss == 0:
                    return 100.0
                
                rs = rma_gain / rma_loss
                rsi = 100 - (100 / (1 + rs))
                return rsi
            
            else:
                raise IndicatorCalculationError(f"不支援的指標類型: {indicator_name}")
                
        except IndicatorCalculationError:
            raise
        except Exception as e:
            logger.error(f"CalculateTechnicalIndicatorUseCase._calculate_indicator - 計算指標時發生錯誤: {str(e)}")
            raise IndicatorCalculationError(f"計算技術指標失敗: {str(e)}")
    
    @handle_app_errors
    def execute(self, input_dto: CalculateTechnicalIndicatorInputDTO) -> CalculateTechnicalIndicatorOutputDTO:
        """
        執行計算技術指標流程
        
        Args:
            input_dto: 計算技術指標輸入 DTO
            
        Returns:
            CalculateTechnicalIndicatorOutputDTO: 計算技術指標輸出 DTO
            
        Raises:
            IndicatorCalculationError: 技術指標計算失敗
        """
        logger.info(
            f"CalculateTechnicalIndicatorUseCase.execute - "
            f"開始計算技術指標 symbol={input_dto.symbol} date={input_dto.date} "
            f"indicator_name={input_dto.indicator_name}"
        )
        
        try:
            # 1. 生成參數 hash
            params_hash = self._generate_params_hash(input_dto.parameters)
            
            # 2. 建立 cache key
            cache_key = IndicatorCacheKey(
                symbol=input_dto.symbol,
                date=input_dto.date,
                indicator_name=input_dto.indicator_name,
                params_hash=params_hash
            )
            
            # 3. 查詢快取
            cached_indicator = self.indicator_cache_repository.get(cache_key)
            if cached_indicator:
                logger.info(
                    f"CalculateTechnicalIndicatorUseCase.execute - "
                    f"從快取取得指標 symbol={input_dto.symbol} indicator_name={input_dto.indicator_name}"
                )
                return CalculateTechnicalIndicatorOutputDTO(value=cached_indicator.value)
            
            # 4. 取得 K 線資料（需要取得足夠的歷史資料用於計算）
            # 注意：指標計算使用 K 線數量（筆數），而非天數。例如 SMA60 使用最近 60 根 K 線，
            # 如果期間有假日（沒有 K 線資料），則自動跳過，只計算實際存在的 K 線資料。
            indicator_name_upper = input_dto.indicator_name.upper()
            period = int(input_dto.parameters.get("period", 20))  # period 表示需要的 K 線筆數，不是天數
            
            # 取得目標日期之前的所有 K 線資料（不限制數量，確保能取得足夠的歷史資料）
            # 注意：find_by_symbol 只返回實際存在的 K 線資料（假日等會自動跳過）
            # 然後取最後 period 筆 K 線資料用於計算（因為資料按日期升序排列）
            klines = self.kline_repository.find_by_symbol(
                symbol=input_dto.symbol,
                start_date=None,  # 從最早開始
                end_date=input_dto.date,  # 到目標日期為止
                limit=None  # 不限制數量，取得所有歷史 K 線資料
            )
            
            # 檢查是否有足夠的 K 線資料（使用 K 線筆數檢查，不是天數）
            if not klines or len(klines) < period:
                raise IndicatorCalculationError(
                    f"無法取得足夠的 K 線資料來計算指標，需要至少 {period} 筆 K 線，但只有 {len(klines) if klines else 0} 筆"
                )
            
            # 取最後 period 筆 K 線資料（使用 K 線數量，不是天數）
            klines = klines[-period:]
            
            # 5. 計算技術指標
            indicator_value = self._calculate_indicator(
                indicator_name=input_dto.indicator_name,
                parameters=input_dto.parameters,
                kline_data=klines
            )
            
            # 6. 建立 TechnicalIndicator Entity
            computed_at = datetime.now()
            indicator = TechnicalIndicator.create(
                name=input_dto.indicator_name,
                parameters=input_dto.parameters,
                value=indicator_value,
                computed_at=computed_at
            )
            
            # 7. 保存至 Repository 和 Cache
            # 注意：需要使用 save_with_symbol_and_date 方法
            if hasattr(self.indicator_repository, 'save_with_symbol_and_date'):
                self.indicator_repository.save_with_symbol_and_date(
                    symbol=input_dto.symbol,
                    date=input_dto.date,
                    indicator=indicator
                )
            else:
                # 如果 Repository 不支援，只保存到快取
                logger.warn(
                    f"CalculateTechnicalIndicatorUseCase.execute - "
                    f"IndicatorRepository 不支援 save_with_symbol_and_date，僅保存到快取"
                )
            
            # 保存到快取
            self.indicator_cache_repository.set(cache_key, indicator)
            
            logger.info(
                f"CalculateTechnicalIndicatorUseCase.execute - "
                f"成功計算技術指標 symbol={input_dto.symbol} indicator_name={input_dto.indicator_name} value={indicator_value}"
            )
            
            return CalculateTechnicalIndicatorOutputDTO(value=indicator_value)
            
        except DomainIndicatorCalculationError as e:
            logger.error(f"CalculateTechnicalIndicatorUseCase.execute - DomainIndicatorCalculationError: {str(e)}")
            raise IndicatorCalculationError(f"技術指標計算失敗: {str(e)}")
        except IndicatorCalculationError:
            raise
        except Exception as e:
            logger.error(f"CalculateTechnicalIndicatorUseCase.execute - 未預期的錯誤: {str(e)}")
            raise IndicatorCalculationError(f"計算技術指標失敗: {str(e)}")

