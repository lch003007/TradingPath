"""
indicator_calculator.py - 有狀態的指標計算器 Domain Entity

這個實體用於批量計算日期區間內的所有指標值，避免重複查詢數據庫。
適用於回測等需要計算大量日期的場景。
"""

from datetime import date
from typing import Dict, Optional, List
import bisect
from src.contexts.indicator_engine.domain.errors import IndicatorCalculationError
from src.core.logger.logger import logger


class IndicatorCalculator:
    """
    有狀態的指標計算器
    
    初始化時傳入日期區間，會一次性計算該區間內所有日期的指標值。
    之後可以通過 get_value(date) 快速獲取結果。
    """
    
    def __init__(
        self,
        symbol: str,
        indicator_name: str,
        parameters: dict,
        kline_data_map: Dict[date, Dict[str, float]],
        start_date: date,
        end_date: date
    ):
        """
        初始化指標計算器
        
        Args:
            symbol: 股票代碼
            indicator_name: 指標名稱（如 "SMA", "EMA", "RSI"）
            parameters: 指標參數（如 {"period": 60}）
            kline_data_map: K線數據字典，key為date，value為{"open": ..., "high": ..., "low": ..., "close": ..., "volume": ...}
            start_date: 開始日期
            end_date: 結束日期
        """
        self.symbol = symbol
        self.indicator_name = indicator_name.upper()
        self.parameters = parameters
        self.kline_data_map = kline_data_map
        self.start_date = start_date
        self.end_date = end_date
        
        # 預先排序所有K線數據的日期列表（包括 start_date 之前的歷史數據，用於計算指標）
        # 注意：所有獲取到的K線數據都需要，不僅僅是 start_date 到 end_date
        all_sorted_dates = sorted(kline_data_map.keys())
        self.sorted_dates = all_sorted_dates  # 所有日期的排序列表
        
        # 計算指標值並緩存（key: date, value: float）
        # 只計算 start_date 到 end_date 範圍內的指標值
        self._values_cache: Dict[date, float] = {}
        self._calculate_all_values()
    
    def _calculate_all_values(self):
        """預先計算日期區間內所有日期的指標值（只計算 start_date 到 end_date 範圍）"""
        # 只計算 start_date 到 end_date 範圍內的指標值
        target_dates = [d for d in self.sorted_dates if self.start_date <= d <= self.end_date]
        logger.debug(f"IndicatorCalculator._calculate_all_values - 開始計算 {self.symbol} {self.indicator_name} 在 {len(target_dates)} 個日期的指標值（總共 {len(self.sorted_dates)} 個K線數據）")
        
        for target_date in target_dates:
            try:
                value = self._calculate_value_for_date(target_date)
                self._values_cache[target_date] = value
            except Exception as e:
                logger.warn(f"IndicatorCalculator._calculate_all_values - 計算 {target_date} 的指標值失敗: {e}")
                # 如果某個日期計算失敗，跳過該日期（不緩存）
                continue
        
        logger.debug(f"IndicatorCalculator._calculate_all_values - 完成計算，共 {len(self._values_cache)} 個有效值")
    
    def _calculate_value_for_date(self, target_date: date) -> float:
        """
        計算指定日期的指標值
        
        Args:
            target_date: 目標日期
            
        Returns:
            指標值
        """
        # 性能優化：使用二分查找篩選出 <= target_date 的所有日期（從所有K線數據中篩選，包括 start_date 之前的歷史數據）
        # 使用 bisect_right 找到第一個 > target_date 的位置，然後切片
        idx = bisect.bisect_right(self.sorted_dates, target_date)
        available_dates = self.sorted_dates[:idx]
        
        if not available_dates:
            raise IndicatorCalculationError(f"無法取得 K 線資料用於計算指標 {self.indicator_name}")
        
        # 根據指標類型決定需要多少筆資料
        period = int(self.parameters.get("period", 20))
        
        if self.indicator_name == "RSI":
            required_count = period + 1
        else:
            required_count = period
        
        if len(available_dates) < required_count:
            raise IndicatorCalculationError(
                f"計算 {self.indicator_name} 需要至少 {required_count} 筆 K 線資料，但只有 {len(available_dates)} 筆"
            )
        
        # 取最後 required_count 筆資料
        selected_dates = available_dates[-required_count:]
        
        # 獲取收盤價列表
        closes = [self.kline_data_map[d]["close"] for d in selected_dates]
        
        # 根據指標類型計算
        if self.indicator_name == "SMA":
            # 簡單移動平均線
            return sum(closes) / len(closes)
        
        elif self.indicator_name == "EMA":
            # 指數移動平均線
            alpha = self.parameters.get("alpha", 2.0 / (period + 1))
            ema = closes[0]
            for close in closes[1:]:
                ema = alpha * close + (1 - alpha) * ema
            return ema
        
        elif self.indicator_name == "RSI":
            # 相對強弱指標（使用 RMA/Wilder's Smoothing）
            period = self.parameters.get("period", 14)
            
            if len(closes) < period + 1:
                raise IndicatorCalculationError(
                    f"計算 RSI 需要至少 {period + 1} 筆 K 線資料，但只有 {len(closes)} 筆"
                )
            
            # 計算價格變化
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
            raise IndicatorCalculationError(f"不支援的指標類型: {self.indicator_name}")
    
    def get_value(self, target_date: date) -> Optional[float]:
        """
        獲取指定日期的指標值（從緩存中讀取）
        
        Args:
            target_date: 目標日期
            
        Returns:
            指標值，如果該日期沒有數據則返回 None
        """
        return self._values_cache.get(target_date)
    
    def has_value(self, target_date: date) -> bool:
        """
        檢查指定日期是否有指標值
        
        Args:
            target_date: 目標日期
            
        Returns:
            是否有值
        """
        return target_date in self._values_cache

