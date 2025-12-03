"""
factories.py - 測試工廠類別
建立測試資料的工廠類別
"""

from datetime import datetime
import uuid

from src.contexts.strategy_language.domain.entities.strategy import Strategy
from src.contexts.strategy_language.domain.entities.strategy_group import StrategyGroup
from src.contexts.strategy_language.domain.entities.strategy_condition import StrategyCondition
from src.contexts.strategy_language.domain.entities.value_objects.strategy_operator import StrategyOperator, OperatorCode
from src.contexts.strategy_language.domain.entities.value_objects.strategy_operand import StrategyOperand, OperandType
from src.contexts.strategy_language.domain.entities.value_objects.logic_tree_node import LogicTreeNode
from src.contexts.strategy_language.domain.entities.value_objects.indicator_key import IndicatorKey


class StrategyFactory:
    """Strategy 實體工廠"""
    
    @staticmethod
    def create_with_name(name: str, **kwargs):
        """建立指定名稱的策略"""
        return Strategy.create(
            name=name, 
            group_id=kwargs.get('group_id', str(uuid.uuid4())), 
            root_logic_node_id=kwargs.get('root_logic_node_id', str(uuid.uuid4())), 
            strategy_id=kwargs.get('strategy_id')
        )
    
    @staticmethod
    def create_with_group_id(group_id: str, **kwargs):
        """建立指定群組 ID 的策略"""
        return Strategy.create(
            name=kwargs.get('name', 'Test Strategy'), 
            group_id=group_id,
            root_logic_node_id=kwargs.get('root_logic_node_id', str(uuid.uuid4())),
            strategy_id=kwargs.get('strategy_id')
        )


class StrategyGroupFactory:
    """StrategyGroup 實體工廠"""
    
    @staticmethod
    def create_with_name(name: str, **kwargs):
        """建立指定名稱的策略群組"""
        return StrategyGroup.create(
            name=name, 
            description=kwargs.get('description'),
            group_id=kwargs.get('group_id')
        )


class StrategyOperatorFactory:
    """StrategyOperator 值物件工廠"""
    
    @staticmethod
    def create_comparison_operator(code: str = "GT", **kwargs):
        """建立比較運算子"""
        symbol_map = {
            "GT": ">", "GTE": ">=", "LT": "<", "LTE": "<=", "EQ": "==", "NEQ": "!="
        }
        desc_map = {
            "GT": "大於", "GTE": "大於等於", "LT": "小於", "LTE": "小於等於", 
            "EQ": "等於", "NEQ": "不等於"
        }
        return StrategyOperator(
            code=code,
            symbol=symbol_map.get(code, ">"),
            description=desc_map.get(code, "大於")
        )
    
    @staticmethod
    def create_logical_operator(code: str = "AND", **kwargs):
        """建立邏輯運算子"""
        symbol_map = {"AND": "AND", "OR": "OR", "NOT": "NOT"}
        desc_map = {"AND": "且", "OR": "或", "NOT": "非"}
        return StrategyOperator(
            code=code,
            symbol=symbol_map.get(code, "AND"),
            description=desc_map.get(code, "且")
        )


class StrategyOperandFactory:
    """StrategyOperand 值物件工廠"""
    
    @staticmethod
    def create_constant(value: str, **kwargs):
        """建立常數運算元"""
        return StrategyOperand(type=OperandType.CONSTANT, value=value)
    
    @staticmethod
    def create_indicator(value: str, **kwargs):
        """建立指標運算元"""
        return StrategyOperand(type=OperandType.INDICATOR, value=value)
    
    @staticmethod
    def create_field(value: str, **kwargs):
        """建立欄位運算元"""
        return StrategyOperand(type=OperandType.FIELD, value=value)


class LogicTreeNodeFactory:
    """LogicTreeNode 值物件工廠"""
    
    @staticmethod
    def create_root_node(children_ids: list = None, **kwargs):
        """建立根節點"""
        return LogicTreeNode(
            id=kwargs.get('id', str(uuid.uuid4())),
            parent_id=None,
            children_ids=children_ids or [],
            condition_id=None
        )
    
    @staticmethod
    def create_leaf_node(parent_id: str, condition_id: str, **kwargs):
        """建立葉節點"""
        return LogicTreeNode(
            id=kwargs.get('id', str(uuid.uuid4())),
            parent_id=parent_id,
            children_ids=[],
            condition_id=condition_id
        )


class IndicatorKeyFactory:
    """IndicatorKey 值物件工廠"""
    
    @staticmethod
    def create_with_name(name: str, **kwargs):
        """建立指定名稱的指標 Key"""
        return IndicatorKey(name=name)


class StrategyConditionFactory:
    """StrategyCondition 實體工廠"""
    
    @staticmethod
    def create_with_strategy_id(strategy_id: str, **kwargs):
        """建立指定策略 ID 的條件"""
        operator = kwargs.get('operator', StrategyOperatorFactory.create_comparison_operator())
        left_operand = kwargs.get('left_operand', StrategyOperandFactory.create_constant("100"))
        right_operand = kwargs.get('right_operand', StrategyOperandFactory.create_constant("50"))
        logic_node_id = kwargs.get('logic_node_id', str(uuid.uuid4()))
        return StrategyCondition.create(
            strategy_id=strategy_id,
            operator=operator,
            left_operand=left_operand,
            right_operand=right_operand,
            logic_node_id=logic_node_id,
            condition_id=kwargs.get('condition_id')
        )

