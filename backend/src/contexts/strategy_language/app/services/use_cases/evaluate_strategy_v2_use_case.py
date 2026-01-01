"""
evaluate_strategy_v2_use_case.py - 評估策略 BUY/SELL/PASS（新版條件組合）
"""

import ast
import operator
import re
from typing import Dict, Any, Optional, List

from src.contexts.strategy_language.domain.repositories.strategy_repository import StrategyRepository
from src.contexts.strategy_language.domain.repositories.condition_group_repository import ConditionGroupRepository
from src.contexts.strategy_language.domain.repositories.condition_repository_v2 import ConditionRepositoryV2
from src.contexts.strategy_language.app.dtos.strategy_v2_dto import (
    EvaluateStrategyInputDTO,
    EvaluateStrategyOutputDTO,
)
from src.shared.decorators import handle_app_errors
from src.core.logger.logger import logger


class _SafeEvaluator(ast.NodeVisitor):
    ALLOWED_BINOPS = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Pow: operator.pow,
        ast.Mod: operator.mod,
    }
    ALLOWED_UNARY = {ast.UAdd: operator.pos, ast.USub: operator.neg}

    def __init__(self, variables: Dict[str, Any]):
        self.variables = variables

    def visit(self, node):
        if isinstance(node, ast.Expression):
            return self.visit(node.body)
        if isinstance(node, ast.BinOp):
            return self._binop(node)
        if isinstance(node, ast.UnaryOp):
            return self._unary(node)
        if isinstance(node, ast.Num):
            return node.n
        if isinstance(node, ast.Constant):
            if isinstance(node.value, (int, float)):
                return node.value
            raise ValueError("Only numeric constants allowed")
        if isinstance(node, ast.Name):
            return self._resolve_name(node.id)
        if isinstance(node, ast.Attribute):
            return self._resolve_attr(node)
        raise ValueError(f"Unsupported element: {ast.dump(node)}")

    def _binop(self, node: ast.BinOp):
        op_type = type(node.op)
        if op_type not in self.ALLOWED_BINOPS:
            raise ValueError(f"Operator not allowed: {op_type}")
        left = self.visit(node.left)
        right = self.visit(node.right)
        return self.ALLOWED_BINOPS[op_type](left, right)

    def _unary(self, node: ast.UnaryOp):
        op_type = type(node.op)
        if op_type not in self.ALLOWED_UNARY:
            raise ValueError(f"Unary operator not allowed: {op_type}")
        operand = self.visit(node.operand)
        return self.ALLOWED_UNARY[op_type](operand)

    def _resolve_name(self, name: str):
        if name not in self.variables:
            raise ValueError(f"Unknown variable: {name}")
        val = self.variables[name]
        if val is None:
            raise ValueError(f"Variable {name} is None")
        return val

    def _resolve_attr(self, node: ast.Attribute):
        value = self.visit(node.value)
        attr = node.attr
        if isinstance(value, dict):
            if attr not in value:
                raise ValueError(f"Unknown attribute {attr}")
            val = value[attr]
            if val is None:
                raise ValueError(f"Attribute {attr} is None")
            return val
        raise ValueError("Unsupported attribute resolution")


def _evaluate_expression(
    expr: str, 
    bar: Dict[str, float], 
    indicators: Dict[str, float], 
    trade_last_price: Optional[float], 
    trade_position_size: Optional[float] = None,
    cached_ast: Optional[ast.AST] = None  # 性能優化：預編譯的 AST（如果提供則跳過解析）
) -> float:
    variables = {"bar": bar, "ind": {}, "trade": {}}
    indicators_lower = {k.lower(): v for k, v in indicators.items()} if indicators else {}
    
    # trade.last_trade_price：如果為 None，初始化為 0.0（用於回測初始狀態）
    if trade_last_price is not None:
        variables["trade"]["last_trade_price"] = trade_last_price
        variables["trade"]["lastTradePrice"] = trade_last_price  # compatibility
    else:
        # 檢查表達式是否使用 trade.last_trade_price，如果使用但未提供，初始化為 0.0
        if re.search(r"trade\.(last_trade_price|lastTradePrice)", expr):
            variables["trade"]["last_trade_price"] = 0.0
            variables["trade"]["lastTradePrice"] = 0.0
    
    # trade.position_size：始終初始化（回測初始狀態為 0.0）
    if trade_position_size is not None:
        variables["trade"]["position_size"] = trade_position_size
    else:
        # 如果未提供，初始化為 0.0（回測初始狀態）
        variables["trade"]["position_size"] = 0.0

    # 預先填入指標
    for m in re.findall(r"ind\.([A-Za-z0-9\._]+)", expr):
        val = None
        candidates = [
            m,
            m.lower(),
            m.replace("_", ""),
            m.replace("_", "").lower(),
        ]
        for cand in candidates:
            if indicators and cand in indicators:
                val = indicators[cand]
                break
            if indicators_lower and cand in indicators_lower:
                val = indicators_lower[cand]
                break
        variables["ind"][m] = val if val is not None else None

    # 性能優化：如果提供了預編譯的 AST，使用它；否則解析表達式
    if cached_ast is not None:
        tree = cached_ast
    else:
        tree = ast.parse(expr, mode="eval")
    evaluator = _SafeEvaluator(variables)
    return evaluator.visit(tree)


def _eval_condition_logic(
    logic: str, 
    cond_results: Dict[int, bool],
    cached_postfix: Optional[List[str]] = None  # 性能優化：預編譯的後綴表達式（如果提供則跳過轉換）
) -> bool:
    """
    邏輯表達式：數字代表 condition_id，& | ! ()。
    """
    # 性能優化：如果提供了預編譯的後綴表達式，直接使用；否則進行轉換
    if cached_postfix is not None:
        output = cached_postfix
    else:
        tokens = [t for t in re.split(r"(\d+|[&|()!])", logic.replace(" ", "")) if t]

        # Shunting-yard to postfix
        precedence = {"!": 3, "&": 2, "|": 1}
        output = []
        stack = []
        for tok in tokens:
            if tok.isdigit():
                output.append(tok)
            elif tok == "!":
                stack.append(tok)
            elif tok in ("&", "|"):
                while stack and stack[-1] != "(" and precedence.get(stack[-1], 0) >= precedence[tok]:
                    output.append(stack.pop())
                stack.append(tok)
            elif tok == "(":
                stack.append(tok)
            elif tok == ")":
                while stack and stack[-1] != "(":
                    output.append(stack.pop())
                if stack and stack[-1] == "(":
                    stack.pop()
            else:
                raise ValueError(f"Invalid token in logic: {tok}")
        while stack:
            output.append(stack.pop())

    # Evaluate postfix
    bool_stack = []
    for tok in output:
        if tok.isdigit():
            val = bool(cond_results.get(int(tok), False))
            bool_stack.append(val)
        elif tok == "!":
            v = bool_stack.pop() if bool_stack else False
            bool_stack.append(not v)
        elif tok in ("&", "|"):
            b = bool_stack.pop() if bool_stack else False
            a = bool_stack.pop() if bool_stack else False
            if tok == "&":
                bool_stack.append(a and b)
            else:
                bool_stack.append(a or b)
    return bool_stack[-1] if bool_stack else False


def _compile_logic_to_postfix(logic: str) -> List[str]:
    """
    將邏輯表達式編譯為後綴表達式（用於性能優化預編譯）
    
    Args:
        logic: 邏輯表達式字符串，例如 "(1&2)|3"
        
    Returns:
        後綴表達式列表，例如 ["1", "2", "&", "3", "|"]
    """
    tokens = [t for t in re.split(r"(\d+|[&|()!])", logic.replace(" ", "")) if t]
    precedence = {"!": 3, "&": 2, "|": 1}
    output = []
    stack = []
    for tok in tokens:
        if tok.isdigit():
            output.append(tok)
        elif tok == "!":
            stack.append(tok)
        elif tok in ("&", "|"):
            while stack and stack[-1] != "(" and precedence.get(stack[-1], 0) >= precedence[tok]:
                output.append(stack.pop())
            stack.append(tok)
        elif tok == "(":
            stack.append(tok)
        elif tok == ")":
            while stack and stack[-1] != "(":
                output.append(stack.pop())
            if stack and stack[-1] == "(":
                stack.pop()
        else:
            raise ValueError(f"Invalid token in logic: {tok}")
    while stack:
        output.append(stack.pop())
    return output


class EvaluateStrategyV2UseCase:
    def __init__(
        self,
        strategy_repository: StrategyRepository,
        condition_group_repository: ConditionGroupRepository,
        condition_repository: ConditionRepositoryV2,
    ):
        self.strategy_repository = strategy_repository
        self.condition_group_repository = condition_group_repository
        self.condition_repository = condition_repository

    @handle_app_errors
    def execute(
        self, 
        input_dto: EvaluateStrategyInputDTO, 
        strategy=None,
        condition_groups_cache: Optional[Dict[int, Any]] = None,  # 預查詢的條件組字典 {group_id: ConditionGroup}
        conditions_cache: Optional[Dict[int, Any]] = None,  # 預查詢的條件字典 {condition_id: Condition}
        expression_ast_cache: Optional[Dict[str, ast.AST]] = None,  # 性能優化：表達式 AST 緩存 {expression: AST}
        condition_group_postfix_cache: Optional[Dict[int, List[str]]] = None  # 性能優化：條件組後綴表達式緩存 {group_id: postfix}
    ) -> EvaluateStrategyOutputDTO:
        """
        評估策略
        
        Args:
            input_dto: 評估策略輸入 DTO
            strategy: 策略實體（可選，如果提供則跳過查詢，用於性能優化）
            condition_groups_cache: 預查詢的條件組字典（可選，用於性能優化，避免重複查詢）
            conditions_cache: 預查詢的條件字典（可選，用於性能優化，避免重複查詢）
            expression_ast_cache: 表達式 AST 緩存（可選，用於性能優化，避免重複解析表達式）
            condition_group_postfix_cache: 條件組後綴表達式緩存（可選，用於性能優化，避免重複轉換邏輯表達式）
        
        Returns:
            評估策略輸出 DTO
        """
        # 如果沒有提供策略實體，則查詢（性能優化：回測時可以在外部查詢一次並傳入）
        if strategy is None:
            strategy = self.strategy_repository.find_by_id(input_dto.strategy_id)
            if not strategy:
                raise ValueError(f"Strategy {input_dto.strategy_id} not found")

        bar = input_dto.bar or {}
        indicators = input_dto.indicators or {}
        trade_last_price = input_dto.trade_last_price
        trade_position_size = input_dto.trade_position_size

        # 計算條件結果
        cond_results: Dict[int, bool] = {}

        def eval_condition(condition_id: int) -> bool:
            if condition_id in cond_results:
                return cond_results[condition_id]
            # 性能優化：如果提供了預查詢的條件緩存，使用緩存；否則查詢數據庫
            if conditions_cache and condition_id in conditions_cache:
                cond = conditions_cache[condition_id]
            else:
                cond = self.condition_repository.find_by_id(condition_id)
            if not cond:
                cond_results[condition_id] = False
                return False
            try:
                # 性能優化：如果提供了表達式 AST 緩存，使用緩存的 AST
                left_ast = expression_ast_cache.get(cond.left_expression) if expression_ast_cache else None
                right_ast = expression_ast_cache.get(cond.right_expression) if expression_ast_cache else None
                left = _evaluate_expression(cond.left_expression, bar, indicators, trade_last_price, trade_position_size, cached_ast=left_ast)
                right = _evaluate_expression(cond.right_expression, bar, indicators, trade_last_price, trade_position_size, cached_ast=right_ast)
            except Exception as e:
                logger.warn(f"Evaluate condition failed id={condition_id}: {e}")
                cond_results[condition_id] = False
                return False

            op = cond.operator.upper()
            ok = False
            try:
                if op == "GT":
                    ok = left > right
                elif op == "GTE":
                    ok = left >= right
                elif op == "LT":
                    ok = left < right
                elif op == "LTE":
                    ok = left <= right
                elif op == "EQ":
                    ok = left == right
            except Exception as e:
                logger.warn(f"Compare failed id={condition_id}: {e}")
                ok = False
            cond_results[condition_id] = ok
            return ok

        def eval_group(group_id: int) -> (bool, List[int]):
            if not group_id:
                return False, []
            # 性能優化：如果提供了預查詢的條件組緩存，使用緩存；否則查詢數據庫
            if condition_groups_cache and group_id in condition_groups_cache:
                group = condition_groups_cache[group_id]
            else:
                group = self.condition_group_repository.find_by_id(group_id)
            if not group:
                return False, []
            # 預先解析所涉及的條件 id
            ids = [int(x) for x in re.findall(r"(\d+)", group.conditions_logic)]
            matched = []
            for cid in ids:
                if eval_condition(cid):
                    matched.append(cid)
            # 性能優化：如果提供了條件組後綴表達式緩存，使用緩存的後綴表達式
            cached_postfix = condition_group_postfix_cache.get(group_id) if condition_group_postfix_cache else None
            result = _eval_condition_logic(group.conditions_logic, cond_results, cached_postfix=cached_postfix)
            return result, matched

        buy_ok, buy_matched = eval_group(strategy.buy_condition_group_id)
        sell_ok, sell_matched = eval_group(strategy.sell_condition_group_id)

        decision = "PASS"
        reason = None
        matched = []
        if sell_ok:
            decision = "SELL"
            matched = sell_matched
        elif buy_ok:
            decision = "BUY"
            matched = buy_matched
        else:
            matched = []

        return EvaluateStrategyOutputDTO(
            decision=decision,
            matched_condition_ids=matched,
            reason=reason,
        )

