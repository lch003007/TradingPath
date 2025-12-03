"""
update_strategy_definition_use_case.py - 更新策略定義 Use Case
實作更新策略定義的業務邏輯
"""

from typing import List
from src.contexts.strategy_language.app.dtos.update_strategy_definition_dto import (
    UpdateStrategyDefinitionInputDTO,
    UpdateStrategyDefinitionOutputDTO,
)
from src.contexts.strategy_language.app.errors import StrategyDefinitionError, StrategyNotFoundError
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
from src.contexts.strategy_language.domain.errors import StrategyNotFoundError as DomainStrategyNotFoundError
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class UpdateStrategyDefinitionUseCase:
    """
    更新策略定義 Use Case
    
    流程：
    1. 讀取現有策略，不存在則拋出 StrategyNotFoundError
    2. 覆蓋 Strategy、Group、Conditions、LogicTree
    3. 更新 updatedAt
    4. 寫入 repositories
    5. 回傳 strategy id
    
    錯誤：
    - StrategyDefinitionError: 策略定義更新失敗
    - StrategyNotFoundError: 策略不存在
    """
    
    def __init__(
        self,
        strategy_repository: StrategyRepository,
        strategy_group_repository: StrategyGroupRepository,
        condition_repository: ConditionRepository,
        logic_tree_repository: LogicTreeRepository
    ):
        """
        初始化 UpdateStrategyDefinitionUseCase
        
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
    
    def _dto_to_strategy_entity(self, strategy_dto, existing_strategy: Strategy) -> Strategy:
        """
        將 DTO 轉換為 Strategy Entity（更新現有實體）
        
        Args:
            strategy_dto: 策略 DTO
            existing_strategy: 現有策略實體
            
        Returns:
            Strategy: 更新後的策略實體
        """
        existing_strategy.update_name(strategy_dto.name)
        existing_strategy.update_group(strategy_dto.group_id)
        if strategy_dto.root_logic_node_id:
            existing_strategy.update_root_logic_node(strategy_dto.root_logic_node_id)
        existing_strategy.touch()  # 更新時間戳記
        return existing_strategy
    
    def _dto_to_group_entity(self, group_dto) -> StrategyGroup:
        """
        將 DTO 轉換為 StrategyGroup Entity
        
        Args:
            group_dto: 群組 DTO
            
        Returns:
            StrategyGroup: 策略群組實體
        """
        if group_dto.id:
            existing_group = self.strategy_group_repository.find_by_id(group_dto.id)
            if existing_group:
                existing_group.update_name(group_dto.name)
                if group_dto.description is not None:
                    existing_group.update_description(group_dto.description)
                return existing_group
        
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
        
        if condition_dto.id:
            existing_condition = self.condition_repository.find_by_id(condition_dto.id)
            if existing_condition:
                existing_condition.update_operator(operator)
                existing_condition.update_left_operand(left_operand)
                existing_condition.update_right_operand(right_operand)
                return existing_condition
        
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
    def execute(self, input_dto: UpdateStrategyDefinitionInputDTO) -> UpdateStrategyDefinitionOutputDTO:
        """
        執行更新策略定義流程
        
        Args:
            input_dto: 更新策略定義輸入 DTO
            
        Returns:
            UpdateStrategyDefinitionOutputDTO: 更新策略定義輸出 DTO
            
        Raises:
            StrategyDefinitionError: 策略定義更新失敗
            StrategyNotFoundError: 策略不存在
        """
        strategy_id = input_dto.strategy.id
        logger.info(
            f"UpdateStrategyDefinitionUseCase.execute - "
            f"開始更新策略定義 strategy_id={strategy_id}"
        )
        
        try:
            # 1. 讀取現有策略，不存在則拋出 StrategyNotFoundError
            existing_strategy = self.strategy_repository.find_by_id(strategy_id)
            if not existing_strategy:
                error_msg = f"找不到策略: {strategy_id}"
                logger.error(f"UpdateStrategyDefinitionUseCase.execute - {error_msg}")
                raise StrategyNotFoundError(error_msg)
            
            # 2. 覆蓋 Strategy、Group、Conditions、LogicTree
            strategy = self._dto_to_strategy_entity(input_dto.strategy, existing_strategy)
            
            # 3. 建立 Groups
            groups = [self._dto_to_group_entity(group_dto) for group_dto in input_dto.groups]
            
            # 4. 建立 LogicTree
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
                logger.info(f"UpdateStrategyDefinitionUseCase.execute - 已儲存群組 group_id={group.id}")
            
            # 儲存邏輯樹節點
            for node in nodes:
                self.logic_tree_repository.save(node)
                logger.info(f"UpdateStrategyDefinitionUseCase.execute - 已儲存節點 node_id={node.id}")
            
            # 儲存條件
            for condition in conditions:
                self.condition_repository.save(condition)
                logger.info(f"UpdateStrategyDefinitionUseCase.execute - 已儲存條件 condition_id={condition.id}")
            
            # 儲存策略（最後儲存，因為需要 root_logic_node_id）
            saved_strategy = self.strategy_repository.save(strategy)
            logger.info(f"UpdateStrategyDefinitionUseCase.execute - 已儲存策略 strategy_id={saved_strategy.id}")
            
            logger.info(
                f"UpdateStrategyDefinitionUseCase.execute - "
                f"成功更新策略定義 strategy_id={saved_strategy.id}"
            )
            
            return UpdateStrategyDefinitionOutputDTO(
                strategy_id=saved_strategy.id,
                success=True
            )
            
        except DomainStrategyNotFoundError as e:
            logger.error(f"UpdateStrategyDefinitionUseCase.execute - DomainStrategyNotFoundError: {str(e)}")
            raise StrategyNotFoundError(f"策略不存在: {str(e)}")
        except StrategyNotFoundError:
            raise
        except StrategyDefinitionError:
            raise
        except Exception as e:
            logger.error(f"UpdateStrategyDefinitionUseCase.execute - 未預期的錯誤: {str(e)}")
            raise StrategyDefinitionError(f"更新策略定義失敗: {str(e)}")


