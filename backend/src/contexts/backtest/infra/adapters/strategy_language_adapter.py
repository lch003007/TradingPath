"""
strategy_language_adapter.py - StrategyLanguage 外部服務適配器
實作 StrategyLanguageService 介面，整合 StrategyLanguage 定義（策略/邏輯樹/條件）、
IndicatorEngine（技術指標）與 MarketData（價格）以動態評估買賣訊號。
"""

import re
from datetime import date
from typing import Dict, Any, Optional, List, Tuple

from src.contexts.backtest.domain.services.strategy_language_service import StrategyLanguageService
from src.contexts.backtest.domain.services.market_data_service import MarketDataService
from src.contexts.backtest.domain.repositories.strategy_position_repository import StrategyPositionRepository
from src.contexts.indicator_engine.app.services.use_cases.calculate_technical_indicator_use_case import CalculateTechnicalIndicatorUseCase
from src.contexts.indicator_engine.app.dtos.calculate_technical_indicator_dto import CalculateTechnicalIndicatorInputDTO
from src.contexts.strategy_language.domain.repositories.strategy_repository import StrategyRepository
from src.contexts.strategy_language.domain.repositories.condition_repository import ConditionRepository
from src.contexts.strategy_language.domain.repositories.logic_tree_repository import LogicTreeRepository
from src.contexts.strategy_language.domain.entities.strategy_condition import StrategyCondition
from src.contexts.strategy_language.domain.entities.value_objects.strategy_operand import StrategyOperand, OperandType
from src.contexts.strategy_language.domain.entities.value_objects.strategy_operator import StrategyOperator
from src.contexts.strategy_language.domain.repositories.strategy_rule_repository import StrategyRuleRepository
from src.contexts.strategy_language.domain.entities.strategy_rule import StrategyRule
from src.contexts.strategy_language.domain.entities.value_objects.rule_side import RuleSide
from src.contexts.backtest.infra.rules.expression_evaluator import evaluate_expression, TradeStateRequiredError
from src.core.logger.logger import logger


class StrategyLanguageAdapter(StrategyLanguageService):
    """
    StrategyLanguage 外部服務適配器
    
    依照 StrategyLanguage Context 的策略定義（邏輯樹 + 條件 + 運算元）
    動態計算買/賣訊號，不再寫死策略。
    """
    
    def __init__(
        self,
        calculate_indicator_use_case: CalculateTechnicalIndicatorUseCase,
        market_data_service: MarketDataService,
        strategy_repository: StrategyRepository,
        condition_repository: ConditionRepository,
        logic_tree_repository: LogicTreeRepository,
        strategy_position_repository: Optional[StrategyPositionRepository] = None,
        strategy_rule_repository: Optional[StrategyRuleRepository] = None,
    ):
        """
        初始化 StrategyLanguage 適配器
        
        Args:
            calculate_indicator_use_case: 計算技術指標 Use Case
            market_data_service: 市場資料服務（用於取得價格）
            strategy_repository: 策略儲存庫（讀取根邏輯節點等）
            condition_repository: 策略條件儲存庫
            logic_tree_repository: 邏輯樹儲存庫
            strategy_position_repository: 策略持倉儲存庫（用於持倉判斷，可選）
        """
        self.calculate_indicator_use_case = calculate_indicator_use_case
        self.market_data_service = market_data_service
        self.strategy_repository = strategy_repository
        self.condition_repository = condition_repository
        self.logic_tree_repository = logic_tree_repository
        self.strategy_position_repository = strategy_position_repository
        self.strategy_rule_repository = strategy_rule_repository
    
    def evaluate(self, strategy_id: int, symbol: str, date: date) -> Dict[str, Any]:
        """
        評估策略對特定股票在指定日期的訊號。
        - 無持倉時：策略條件成立 → BUY
        - 有持倉時：策略條件成立 → SELL
        """
        try:
            logger.debug(f"StrategyLanguageAdapter.evaluate - 評估策略 strategy_id={strategy_id}, symbol={symbol}, date={date}")
            
            strategy = self.strategy_repository.find_by_id(strategy_id)
            if not strategy:
                raise ValueError(f"策略 {strategy_id} 不存在")
            
            kline_fields = self.market_data_service.get_kline_fields(symbol, date)
            if not kline_fields:
                return {
                    "signal": None,
                    "confidence": 0.0,
                    "reason": "無法取得 K 線資料",
                }
            current_price = kline_fields.get("close")
            position = self._get_position_info(strategy_id, symbol, current_price)
            
            context = {
                "symbol": symbol,
                "date": date,
                "current_price": current_price,
                "position": position,
                "indicator_cache": {},
                "kline_fields": kline_fields,
                "node_cache": {},
                "condition_cache": {},
            }
            # 若有 StrategyRule，優先使用規則；否則沿用邏輯樹
            rules = self.strategy_rule_repository.find_by_strategy(strategy_id) if self.strategy_rule_repository else []
            if rules:
                result = self._evaluate_rules(rules, context)
                result.update(
                    {
                        "current_price": current_price,
                        "has_position": position["has_position"],
                        "position_qty": position["quantity"],
                        "avg_price": position["avg_price"],
                        "profit_rate": position["profit_rate"],
                    }
                )
                return result

            root_node_id = strategy.root_logic_node_id
            if not root_node_id:
                raise ValueError(f"策略 {strategy_id} 缺少 root_logic_node_id")
            
            tree_result = self._evaluate_node(root_node_id, context)
            
            signal = None
            confidence = 1.0 if tree_result else 0.0
            reason = "條件未觸發"
            price_source = "close"
            order_pct = None
            sell_pct = None
            
            if position["has_position"]:
                if tree_result:
                    signal = "SELL"
                    reason = "持倉中且賣出條件成立"
                else:
                    signal = None
                    reason = "持倉中但賣出條件不成立"
            else:
                if tree_result:
                    signal = "BUY"
                    reason = "無持倉且買入條件成立"
                else:
                    signal = None
                    reason = "無持倉且買入條件不成立"
            
            result = {
                "signal": signal,
                "confidence": confidence,
                "current_price": current_price,
                "reason": reason,
                "price_source": price_source,
                "order_pct": order_pct,
                "sell_pct": sell_pct,
                "tree_result": tree_result,
                "has_position": position["has_position"],
                "position_qty": position["quantity"],
                "avg_price": position["avg_price"],
                "profit_rate": position["profit_rate"],
            }
            
            logger.debug(f"StrategyLanguageAdapter.evaluate - 評估結果 signal={signal}, reason={reason}")
            return result
            
        except ValueError:
            raise
        except Exception as e:
            logger.error(f"StrategyLanguageAdapter.evaluate - 評估策略時發生錯誤: {str(e)}")
            raise ValueError(f"策略評估失敗: {str(e)}")
    
    # ------------------------- private helpers ------------------------- #
    
    def _get_position_info(self, strategy_id: int, symbol: str, current_price: float) -> Dict[str, Any]:
        """取得持倉資訊與 profit_rate。"""
        has_position = False
        avg_price = None
        quantity = 0.0
        profit_rate = None
        last_trade_price = None
        
        if not self.strategy_position_repository:
            return {"has_position": False, "avg_price": None, "quantity": 0.0, "profit_rate": None}
        
        try:
            position = self.strategy_position_repository.find_by_strategy_id_and_symbol(
                strategy_id=strategy_id,
                symbol=symbol
            )
            if position and position.get("quantity", 0) > 0:
                quantity = float(position.get("quantity", 0))
                avg_price = position.get("avg_price")
                has_position = quantity > 0 and avg_price is not None
                last_trade_price = avg_price
                if has_position and avg_price and avg_price > 0:
                    profit_rate = (current_price - avg_price) / avg_price
        except Exception as e:
            logger.warn(f"StrategyLanguageAdapter - 讀取持倉失敗: {e}")
        
        return {
            "has_position": has_position,
            "avg_price": avg_price,
            "quantity": quantity,
            "profit_rate": profit_rate,
            "last_trade_price": last_trade_price,
        }

    def _evaluate_rules(self, rules: List[StrategyRule], context: Dict[str, Any]) -> Dict[str, Any]:
        """依據策略規則（expression1 operator expression2 + side）評估買/賣訊號。"""
        symbol = context["symbol"]
        date = context["date"]
        current_price = context["current_price"]
        kline_fields = context["kline_fields"]
        position = context["position"]

        # 僅在當前持倉狀態下評估對應 side 的規則
        if position["has_position"]:
            target_side = RuleSide.SELL
        else:
            target_side = RuleSide.BUY

        bar_values = {
            "open": kline_fields.get("open"),
            "high": kline_fields.get("high"),
            "low": kline_fields.get("low"),
            "close": kline_fields.get("close"),
            "volume": kline_fields.get("volume"),
        }

        def indicator_getter(token: str) -> float:
            ind_name, params = self._parse_indicator_token(token)
            cache_key = (ind_name, tuple(sorted(params.items())), date, symbol)
            indicator_cache = context["indicator_cache"]
            if cache_key in indicator_cache:
                return indicator_cache[cache_key]
            indicator_input = CalculateTechnicalIndicatorInputDTO(
                symbol=symbol,
                date=date,
                indicator_name=ind_name,
                parameters=params,
            )
            indicator_result = self.calculate_indicator_use_case.execute(indicator_input)
            indicator_cache[cache_key] = indicator_result.value
            return indicator_result.value

        trade_state = {"lastPrice": position.get("last_trade_price")}

        for rule in rules:
            if rule.side != target_side:
                continue
            try:
                left = evaluate_expression(
                    rule.expression1,
                    bar_values=bar_values,
                    indicator_getter=indicator_getter,
                    trade_state=trade_state,
                )
                right = evaluate_expression(
                    rule.expression2,
                    bar_values=bar_values,
                    indicator_getter=indicator_getter,
                    trade_state=trade_state,
                )
                if left is None or right is None:
                    continue
                if self._compare_rule(left, rule.operator, right):
                    return {
                        "signal": rule.side.value,
                        "confidence": 1.0,
                        "reason": f"規則 {rule.id} 成立",
                        "price_source": rule.price_source,
                        "order_pct": rule.order_pct,
                        "sell_pct": rule.sell_pct,
                    }
            except TradeStateRequiredError:
                # 需要 trade.lastPrice 但尚無交易，視為暫不成立
                continue
            except Exception as e:
                logger.warn(f"StrategyLanguageAdapter - 評估規則失敗 rule_id={rule.id}: {e}")
                continue

        return {
            "signal": None,
            "confidence": 0.0,
            "reason": "無規則成立",
            "price_source": None,
            "order_pct": None,
            "sell_pct": None,
        }

    def _compare_rule(self, left: float, op: str, right: float) -> bool:
        op = op.strip()
        if op == ">":
            return left > right
        if op == ">=":
            return left >= right
        if op == "<":
            return left < right
        if op == "<=":
            return left <= right
        if op == "=":
            return left == right
        return False

    def _parse_indicator_token(self, token: str) -> Tuple[str, Dict[str, Any]]:
        """
        解析像 SMA60 / EMA20 / RSI14 / MACD12_26_9
        """
        t = token.strip().upper()
        m = re.match(r"([A-Z]+)([0-9_]+)?", t)
        if not m:
            return t, {}
        name = m.group(1)
        nums_raw = m.group(2) or ""
        nums = [int(x) for x in nums_raw.strip("_").split("_") if x.isdigit()]

        if name in ("SMA", "EMA", "RSI"):
            period = nums[0] if nums else 14
            return name, {"period": period}
        if name == "MACD":
            fast, slow, signal = (nums + [12, 26, 9])[:3]
            return name, {"fast": fast, "slow": slow, "signal": signal}
        return name, {}
    
    def _evaluate_node(self, node_id: int, context: Dict[str, Any]) -> bool:
        """遞迴評估邏輯樹節點，子節點聚合支援 AND / OR（預設 AND）。"""
        node_cache = context["node_cache"]
        if node_id in node_cache:
            node = node_cache[node_id]
        else:
            node = self.logic_tree_repository.find_by_id(node_id)
            if not node:
                logger.warn(f"StrategyLanguageAdapter - 找不到邏輯節點 id={node_id}")
                return False
            node_cache[node_id] = node
        
        condition_result = True
        if node.condition_id:
            condition_result = self._evaluate_condition(node.condition_id, context)
        
        children_results: List[bool] = []
        for child_id in node.children_ids:
            children_results.append(self._evaluate_node(child_id, context))
        
        aggregation = getattr(node, "aggregation", "AND") or "AND"
        aggregation = aggregation.upper()
        if children_results:
            if aggregation == "OR":
                children_combined = any(children_results)
            else:
                children_combined = all(children_results)
        else:
            children_combined = True
        
        return bool(condition_result and children_combined)
    
    def _evaluate_condition(self, condition_id: int, context: Dict[str, Any]) -> bool:
        """評估單一策略條件。支援比較運算子與邏輯運算子。"""
        condition_cache = context["condition_cache"]
        if condition_id in condition_cache:
            condition: StrategyCondition = condition_cache[condition_id]
        else:
            condition = self.condition_repository.find_by_id(condition_id)
            if not condition:
                logger.warn(f"StrategyLanguageAdapter - 找不到條件 id={condition_id}")
                return False
            condition_cache[condition_id] = condition
        
        op: StrategyOperator = condition.operator
        left = self._resolve_operand(condition.left_operand, context)
        right = self._resolve_operand(condition.right_operand, context)
        
        if left is None or (right is None and op.code != "NOT"):
            return False
        
        try:
            if op.code == "GT":
                return left > right
            if op.code == "GTE":
                return left >= right
            if op.code == "LT":
                return left < right
            if op.code == "LTE":
                return left <= right
            if op.code == "EQ":
                return left == right
            if op.code == "NEQ":
                return left != right
            if op.code == "AND":
                return bool(left) and bool(right)
            if op.code == "OR":
                return bool(left) or bool(right)
            if op.code == "NOT":
                return not bool(left)
        except Exception as e:
            logger.warn(f"StrategyLanguageAdapter - 評估條件失敗 id={condition_id}: {e}")
            return False
        
        logger.warn(f"StrategyLanguageAdapter - 不支援的運算子 {op.code}，條件視為不成立")
        return False
    
    def _resolve_operand(self, operand: StrategyOperand, context: Dict[str, Any]) -> Optional[float]:
        """將運算元解析為數值/布林。"""
        symbol = context["symbol"]
        date = context["date"]
        current_price = context["current_price"]
        position = context["position"]
        indicator_cache = context["indicator_cache"]
        kline_fields = context.get("kline_fields", {}) or {}
        
        if operand.is_constant():
            try:
                return float(operand.get_numeric_value())
            except Exception:
                return None
        
        if operand.is_field():
            field = operand.value.lower()
            if field in ("close", "price", "current_price"):
                return current_price
            if field == "open":
                return kline_fields.get("open")
            if field == "high":
                return kline_fields.get("high")
            if field == "low":
                return kline_fields.get("low")
            if field == "volume":
                return kline_fields.get("volume")
            if field == "profit_rate":
                return position.get("profit_rate")
            if field == "position_qty":
                return position.get("quantity")
            if field == "avg_price":
                return position.get("avg_price")
            if field == "has_position":
                return 1.0 if position.get("has_position") else 0.0
            return None
        
        if operand.is_indicator():
            indicator_name, params = self._parse_indicator_value(operand.value)
            cache_key = (indicator_name, tuple(sorted(params.items())), date, symbol)
            if cache_key in indicator_cache:
                return indicator_cache[cache_key]
            try:
                indicator_input = CalculateTechnicalIndicatorInputDTO(
                    symbol=symbol,
                    date=date,
                    indicator_name=indicator_name,
                    parameters=params
                )
                indicator_result = self.calculate_indicator_use_case.execute(indicator_input)
                indicator_value = indicator_result.value
                indicator_cache[cache_key] = indicator_value
                return indicator_value
            except Exception as e:
                logger.warn(f"StrategyLanguageAdapter - 指標計算失敗 {operand.value}: {e}")
                return None
        
        return None
    
    def _parse_indicator_value(self, value: str) -> Tuple[str, Dict[str, Any]]:
        """
        解析指標名稱與參數。
        約定：
        - "SMA_60" → name="SMA", params={"period": 60}
        - "EMA_20" → name="EMA", params={"period": 20}
        - "RSI_14" → name="RSI", params={"period": 14}
        - "MACD_12_26_9" → name="MACD", params={"fast":12, "slow":26, "signal":9}
        - "MACD" → 使用預設 fast=12, slow=26, signal=9
        """
        parts = value.strip().upper().split("_")
        name = parts[0]
        nums = [int(p) for p in parts[1:] if re.match(r"^-?\d+$", p)]
        
        if name in ("SMA", "EMA", "RSI"):
            period = nums[0] if nums else 14
            return name, {"period": period}
        if name == "MACD":
            fast, slow, signal = (nums + [12, 26, 9])[:3]
            return name, {"fast": fast, "slow": slow, "signal": signal}
        
        return name, {}

