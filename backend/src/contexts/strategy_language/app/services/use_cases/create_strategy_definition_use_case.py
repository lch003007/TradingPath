"""
create_strategy_definition_use_case.py - 建立策略定義 Use Case
實作建立策略定義的業務邏輯
"""

from typing import List
from src.contexts.strategy_language.app.dtos.create_strategy_definition_dto import (
    CreateStrategyDefinitionInputDTO,
    CreateStrategyDefinitionOutputDTO,
)
from src.contexts.strategy_language.app.errors import StrategyDefinitionError
from src.contexts.strategy_language.domain.repositories.strategy_repository import StrategyRepository
from src.contexts.strategy_language.domain.repositories.strategy_group_repository import StrategyGroupRepository
from src.contexts.strategy_language.domain.repositories.condition_repository import ConditionRepository
from src.contexts.strategy_language.domain.repositories.logic_tree_repository import LogicTreeRepository
from src.contexts.strategy_language.domain.entities.strategy import Strategy
from src.contexts.strategy_language.domain.entities.strategy_group import StrategyGroup
from src.contexts.strategy_language.domain.entities.strategy_condition import StrategyCondition
from src.contexts.strategy_language.domain.entities.value_objects.logic_tree_node import LogicTreeNode
from src.contexts.strategy_language.domain.entities.value_objects.strategy_operator import StrategyOperator
from src.contexts.strategy_language.domain.entities.value_objects.strategy_operand import StrategyOperand, OperandType
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class CreateStrategyDefinitionUseCase:
    """
    建立策略定義 Use Case
    
    流程：
    1. 確認 Strategy 是否不存在
    2. 建立 Strategy、Groups、Conditions、LogicTree
    3. 寫入 repositories
    4. 回傳 strategy id
    
    錯誤：
    - StrategyDefinitionError: 策略定義建立失敗
    """
    
    def __init__(
        self,
        strategy_repository: StrategyRepository,
        strategy_group_repository: StrategyGroupRepository,
        condition_repository: ConditionRepository,
        logic_tree_repository: LogicTreeRepository
    ):
        """
        初始化 CreateStrategyDefinitionUseCase
        
        Args:
            strategy_repository: 策略儲存庫
            strategy_group_repository: 策略群組儲存庫
            condition_repository: 條件儲存庫
            logic_tree_repository: 邏輯樹儲存庫
        """
        self.strategy_repository = strategy_repository
        self.strategy_group_repository = strategy_group_repository
        self.condition_repository = condition_repository
        self.logic_tree_repository = logic_tree_repository
    
    def _dto_to_strategy_entity(self, strategy_dto) -> Strategy:
        """
        將 DTO 轉換為 Strategy Entity
        
        Args:
            strategy_dto: 策略 DTO
            
        Returns:
            Strategy: 策略實體
        """
        return Strategy.create(
            name=strategy_dto.name,
            group_id=strategy_dto.group_id,
            root_logic_node_id=strategy_dto.root_logic_node_id or "",
            strategy_id=strategy_dto.id
        )
    
    def _dto_to_group_entity(self, group_dto) -> StrategyGroup:
        """
        將 DTO 轉換為 StrategyGroup Entity
        
        Args:
            group_dto: 群組 DTO
            
        Returns:
            StrategyGroup: 策略群組實體
        """
        return StrategyGroup.create(
            name=group_dto.name,
            description=group_dto.description,
            group_id=group_dto.id
        )
    
    def _dto_to_condition_entity(self, condition_dto, strategy_id: str) -> StrategyCondition:
        """
        將 DTO 轉換為 StrategyCondition Entity
        
        Args:
            condition_dto: 條件 DTO
            strategy_id: 策略 ID
            
        Returns:
            StrategyCondition: 策略條件實體
        """
        # 建立運算子
        operator = StrategyOperator(
            code=condition_dto.operator_code,
            symbol=self._get_operator_symbol(condition_dto.operator_code),
            description=self._get_operator_description(condition_dto.operator_code)
        )
        
        # 建立運算元
        left_operand = StrategyOperand(
            type=OperandType[condition_dto.left_type],
            value=condition_dto.left_value
        )
        
        right_operand = StrategyOperand(
            type=OperandType[condition_dto.right_type],
            value=condition_dto.right_value
        )
        
        return StrategyCondition.create(
            strategy_id=strategy_id,
            operator=operator,
            left_operand=left_operand,
            right_operand=right_operand,
            logic_node_id=condition_dto.logic_node_id,
            condition_id=condition_dto.id
        )
    
    def _dto_to_node_entity(self, node_dto) -> LogicTreeNode:
        """
        將 DTO 轉換為 LogicTreeNode Entity
        
        Args:
            node_dto: 節點 DTO
            
        Returns:
            LogicTreeNode: 邏輯樹節點實體
        """
        return LogicTreeNode(
            id=node_dto.id,
            parent_id=node_dto.parent_id,
            children_ids=node_dto.children_ids,
            condition_id=node_dto.condition_id
        )
    
    def _get_operator_symbol(self, code: str) -> str:
        """根據運算子代碼獲取符號"""
        symbol_map = {
            "GT": ">", "GTE": ">=", "LT": "<", "LTE": "<=",
            "EQ": "==", "NEQ": "!=",
            "AND": "AND", "OR": "OR", "NOT": "NOT"
        }
        return symbol_map.get(code, code)
    
    def _get_operator_description(self, code: str) -> str:
        """根據運算子代碼獲取描述"""
        desc_map = {
            "GT": "大於", "GTE": "大於等於", "LT": "小於", "LTE": "小於等於",
            "EQ": "等於", "NEQ": "不等於",
            "AND": "且", "OR": "或", "NOT": "非"
        }
        return desc_map.get(code, code)
    
    @handle_app_errors
    def execute(self, input_dto: CreateStrategyDefinitionInputDTO) -> CreateStrategyDefinitionOutputDTO:
        """
        執行建立策略定義流程
        
        Args:
            input_dto: 建立策略定義輸入 DTO
            
        Returns:
            CreateStrategyDefinitionOutputDTO: 建立策略定義輸出 DTO
            
        Raises:
            StrategyDefinitionError: 策略定義建立失敗
        """
        logger.info(
            f"CreateStrategyDefinitionUseCase.execute - "
            f"開始建立策略定義 strategy_name={input_dto.strategy.name}"
        )
        
        try:
            # 1. 確認 Strategy 是否不存在
            if input_dto.strategy.id:
                existing_strategy = self.strategy_repository.find_by_id(input_dto.strategy.id)
                if existing_strategy:
                    error_msg = f"策略已存在: {input_dto.strategy.id}"
                    logger.error(f"CreateStrategyDefinitionUseCase.execute - {error_msg}")
                    raise StrategyDefinitionError(error_msg)
            
            # 2. 建立 Strategy
            strategy = self._dto_to_strategy_entity(input_dto.strategy)
            
            # 3. 建立 Groups
            groups = [self._dto_to_group_entity(group_dto) for group_dto in input_dto.groups]
            
            # 4. 建立 LogicTree（需要先建立，因為條件可能引用節點）
            nodes = [self._dto_to_node_entity(node_dto) for node_dto in input_dto.logic_tree]
            
            # 找出根節點
            root_nodes = [node for node in nodes if node.is_root()]
            if root_nodes:
                strategy.root_logic_node_id = root_nodes[0].id
            
            # 5. 建立 Conditions
            conditions = [
                self._dto_to_condition_entity(condition_dto, strategy.id)
                for condition_dto in input_dto.conditions
            ]
            
            # 6. 寫入 repositories（按順序：Groups -> LogicTree -> Conditions -> Strategy）
            # 儲存群組
            for group in groups:
                self.strategy_group_repository.save(group)
                logger.info(f"CreateStrategyDefinitionUseCase.execute - 已儲存群組 group_id={group.id}")
            
            # 儲存邏輯樹節點
            for node in nodes:
                self.logic_tree_repository.save(node)
                logger.info(f"CreateStrategyDefinitionUseCase.execute - 已儲存節點 node_id={node.id}")
            
            # 儲存條件
            for condition in conditions:
                self.condition_repository.save(condition)
                logger.info(f"CreateStrategyDefinitionUseCase.execute - 已儲存條件 condition_id={condition.id}")
            
            # 儲存策略（最後儲存，因為需要 root_logic_node_id）
            saved_strategy = self.strategy_repository.save(strategy)
            logger.info(f"CreateStrategyDefinitionUseCase.execute - 已儲存策略 strategy_id={saved_strategy.id}")
            
            logger.info(
                f"CreateStrategyDefinitionUseCase.execute - "
                f"成功建立策略定義 strategy_id={saved_strategy.id}"
            )
            
            return CreateStrategyDefinitionOutputDTO(
                strategy_id=saved_strategy.id,
                success=True
            )
            
        except StrategyDefinitionError:
            raise
        except Exception as e:
            logger.error(f"CreateStrategyDefinitionUseCase.execute - 未預期的錯誤: {str(e)}")
            raise StrategyDefinitionError(f"建立策略定義失敗: {str(e)}")


