"""
expression_evaluator.py - 安全運算式求值 (bar.*, ind.*, trade.lastPrice)
"""

import ast
import operator
from typing import Dict, Any, Callable


class TradeStateRequiredError(Exception):
    pass


class SafeExpressionEvaluator(ast.NodeVisitor):
    ALLOWED_BINOPS = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Pow: operator.pow,
        ast.Mod: operator.mod,
    }

    ALLOWED_UNARY = {
        ast.UAdd: operator.pos,
        ast.USub: operator.neg,
    }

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
        if isinstance(node, ast.Constant):  # py3.8+
            if isinstance(node.value, (int, float)):
                return node.value
            raise ValueError("Only numeric constants allowed")
        if isinstance(node, ast.Name):
            return self._resolve_name(node.id)
        if isinstance(node, ast.Attribute):
            return self._resolve_attr(node)
        raise ValueError(f"Unsupported expression element: {ast.dump(node)}")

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
        # support dotted like bar.open, ind.SMA60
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


def evaluate_expression(
    expr: str,
    bar_values: Dict[str, float],
    indicator_getter: Callable[[str], float],
    trade_state: Dict[str, Any],
) -> float:
    """
    expr 可用:
    - bar.open/high/low/close/volume  -> bar dict
    - ind.SMA60 / ind.EMA20 ...       -> 透過 indicator_getter(name)
    - trade.lastPrice                 -> 需存在 trade_state['lastPrice']
    """
    expr = expr.strip()
    # Pre-resolve prefix variables
    variables: Dict[str, Any] = {
        "bar": bar_values,
        "ind": {},
        "trade": {},
    }

    # Lazy indicator resolution: when encountering Name/Attr, we may need to resolve ind.*
    # To simplify, pre-scan tokens starting with "ind." and fill values.
    # Very naive scan:
    import re
    indicators = set(re.findall(r"ind\.([A-Za-z0-9_]+)", expr))
    for ind_name in indicators:
        variables["ind"][ind_name] = indicator_getter(ind_name)

    # trade.lastPrice
    if "lastPrice" in trade_state:
        variables["trade"]["lastPrice"] = trade_state["lastPrice"]
    elif "trade.lastPrice" in expr:
        raise TradeStateRequiredError("TRADE_STATE_REQUIRED")

    tree = ast.parse(expr, mode="eval")
    evaluator = SafeExpressionEvaluator(variables)
    return evaluator.visit(tree)

