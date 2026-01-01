"""
manage_condition_use_case.py - Condition CRUD
"""

from typing import List, Set
import ast
import re
from src.contexts.strategy_language.app.dtos.condition_dto import (
    CreateConditionInputDTO,
    UpdateConditionInputDTO,
    ConditionDTO,
    ListConditionsOutputDTO,
    DeleteConditionOutputDTO,
)
from src.contexts.strategy_language.domain.repositories.condition_repository_v2 import ConditionRepositoryV2
from src.contexts.strategy_language.domain.entities.condition import Condition
from src.shared.decorators import handle_app_errors
from src.core.logger.logger import logger


class ManageConditionUseCase:
    def __init__(self, condition_repository: ConditionRepositoryV2):
        self.condition_repository = condition_repository

    # --- helpers: expression validation ---
    class _ExpressionValidator(ast.NodeVisitor):
        ALLOWED_BINOPS = {
            ast.Add,
            ast.Sub,
            ast.Mult,
            ast.Div,
            ast.Pow,
            ast.Mod,
        }
        ALLOWED_UNARY = {ast.UAdd, ast.USub}
        BAR_FIELDS: Set[str] = {"open", "high", "low", "close", "volume"}
        # Support both snake/camel for compatibility
        TRADE_FIELDS: Set[str] = {"last_trade_price", "lastTradePrice", "position_size"}

        def visit(self, node):
            if isinstance(node, ast.Expression):
                return self.visit(node.body)
            if isinstance(node, ast.BinOp):
                return self._binop(node)
            if isinstance(node, ast.UnaryOp):
                return self._unary(node)
            if isinstance(node, ast.Constant):
                if isinstance(node.value, (int, float)):
                    return
                raise ValueError("Only numeric constants are allowed")
            if isinstance(node, ast.Num):  # py <3.8
                return
            if isinstance(node, ast.Name):
                # 不允許裸變數，必須是 bar/ind/trade 屬性
                raise ValueError(f"Unsupported bare variable: {node.id}")
            if isinstance(node, ast.Attribute):
                return self._attr(node)
            raise ValueError(f"Unsupported syntax: {ast.dump(node)}")

        def _binop(self, node: ast.BinOp):
            if type(node.op) not in self.ALLOWED_BINOPS:
                raise ValueError("Operator not allowed")
            self.visit(node.left)
            self.visit(node.right)

        def _unary(self, node: ast.UnaryOp):
            if type(node.op) not in self.ALLOWED_UNARY:
                raise ValueError("Unary operator not allowed")
            self.visit(node.operand)

        def _attr(self, node: ast.Attribute):
            # 支援 bar.xxx / ind.xxx / trade.lastTradePrice
            if isinstance(node.value, ast.Name):
                root = node.value.id
                field = node.attr
                if root == "bar":
                    if field not in self.BAR_FIELDS:
                        raise ValueError(f"bar.{field} not allowed")
                    return
                if root == "ind":
                    if not re.fullmatch(r"[A-Za-z0-9\._]+", field):
                        raise ValueError("ind.<name> must be alnum/._")
                    return
                if root == "trade":
                    if field not in self.TRADE_FIELDS:
                        raise ValueError("trade only supports last_trade_price (or lastTradePrice for compatibility), position_size")
                    return
                raise ValueError(f"Unknown root variable: {root}")
            # 不允許更深層鏈式屬性
            raise ValueError("Nested attributes not allowed")

    def _validate_expression(self, expr: str) -> None:
        if not expr or not expr.strip():
            raise ValueError("Expression cannot be empty")
        tree = ast.parse(expr, mode="eval")
        self._ExpressionValidator().visit(tree)

    @handle_app_errors
    def create(self, input_dto: CreateConditionInputDTO) -> ConditionDTO:
        self._validate_expression(input_dto.left_expression)
        self._validate_expression(input_dto.right_expression)
        entity = Condition.create(
            name=input_dto.name,
            left_expression=input_dto.left_expression,
            operator=input_dto.operator,
            right_expression=input_dto.right_expression,
        )
        saved = self.condition_repository.save(entity)
        return ConditionDTO(
            id=saved.id,
            name=saved.name,
            left_expression=saved.left_expression,
            operator=saved.operator,
            right_expression=saved.right_expression,
        )

    @handle_app_errors
    def update(self, input_dto: UpdateConditionInputDTO) -> ConditionDTO:
        self._validate_expression(input_dto.left_expression)
        self._validate_expression(input_dto.right_expression)
        entity = Condition.create(
            name=input_dto.name,
            left_expression=input_dto.left_expression,
            operator=input_dto.operator,
            right_expression=input_dto.right_expression,
            condition_id=input_dto.id,
        )
        saved = self.condition_repository.save(entity)
        return ConditionDTO(
            id=saved.id,
            name=saved.name,
            left_expression=saved.left_expression,
            operator=saved.operator,
            right_expression=saved.right_expression,
        )

    @handle_app_errors
    def list_all(self) -> ListConditionsOutputDTO:
        items: List[Condition] = self.condition_repository.find_all()
        return ListConditionsOutputDTO(
            items=[
                ConditionDTO(
                    id=c.id,
                    name=c.name,
                    left_expression=c.left_expression,
                    operator=c.operator,
                    right_expression=c.right_expression,
                )
                for c in items
            ]
        )

    @handle_app_errors
    def delete(self, condition_id: int) -> DeleteConditionOutputDTO:
        ok = self.condition_repository.soft_delete(condition_id)
        return DeleteConditionOutputDTO(success=ok)

