"""
get_strategy_definition_use_case.py - 取得策略定義 Use Case
實作取得策略定義的業務邏輯
"""

from typing import List
from src.contexts.strategy_language.app.dtos.get_strategy_definition_dto import (
    GetStrategyDefinitionInputDTO,
    GetStrategyDefinitionOutputDTO,
    StrategyDTO,
    StrategyGroupDTO,
    StrategyConditionDTO,
    LogicTreeNodeDTO,
)
from src.contexts.strategy_language.app.errors import StrategyNotFoundError
from src.contexts.strategy_language.domain.repositories.strategy_repository import StrategyRepository
from src.contexts.strategy_language.domain.repositories.strategy_group_repository import StrategyGroupRepository
from src.contexts.strategy_language.domain.repositories.condition_repository import ConditionRepository
from src.contexts.strategy_language.domain.repositories.logic_tree_repository import LogicTreeRepository
from src.contexts.strategy_language.domain.errors import StrategyNotFoundError as DomainStrategyNotFoundError
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class GetStrategyDefinitionUseCase:
    """
    取得策略定義 Use Case
    
    流程：
    1. 讀取策略資料
    2. 讀取群組、條件、邏輯樹
    3. 組合完整策略定義並回傳
    
    錯誤：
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
        初始化 GetStrategyDefinitionUseCase
        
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
    
    def _entity_to_strategy_dto(self, strategy) -> StrategyDTO:
        """
        將 Strategy Entity 轉換為 DTO
        
        Args:
            strategy: 策略實體
            
        Returns:
            StrategyDTO: 策略 DTO
        """
        return StrategyDTO(
            id=strategy.id,
            name=strategy.name,
            group_id=strategy.group_id,
            root_logic_node_id=strategy.root_logic_node_id
        )
    
    def _entity_to_group_dto(self, group) -> StrategyGroupDTO:
        """
        將 StrategyGroup Entity 轉換為 DTO
        
        Args:
            group: 策略群組實體
            
        Returns:
            StrategyGroupDTO: 策略群組 DTO
        """
        return StrategyGroupDTO(
            id=group.id,
            name=group.name,
            description=group.description
        )
    
    def _entity_to_condition_dto(self, condition) -> StrategyConditionDTO:
        """
        將 StrategyCondition Entity 轉換為 DTO
        
        Args:
            condition: 策略條件實體
            
        Returns:
            StrategyConditionDTO: 策略條件 DTO
        """
        return StrategyConditionDTO(
            id=condition.id,
            strategy_id=condition.strategy_id,
            operator_code=condition.operator.code,
            left_type=condition.left_operand.type.value,
            left_value=condition.left_operand.value,
            right_type=condition.right_operand.type.value,
            right_value=condition.right_operand.value,
            logic_node_id=condition.logic_node_id
        )
    
    def _entity_to_node_dto(self, node) -> LogicTreeNodeDTO:
        """
        將 LogicTreeNode Entity 轉換為 DTO
        
        Args:
            node: 邏輯樹節點實體
            
        Returns:
            LogicTreeNodeDTO: 邏輯樹節點 DTO
        """
        return LogicTreeNodeDTO(
            id=node.id,
            parent_id=node.parent_id,
            children_ids=node.children_ids,
            condition_id=node.condition_id
        )
    
    def _collect_all_nodes(self, root_node_id: str) -> List:
        """
        遞迴收集所有子節點
        
        Args:
            root_node_id: 根節點 ID
            
        Returns:
            List: 所有節點列表
        """
        all_nodes = []
        root_node = self.logic_tree_repository.find_by_id(root_node_id)
        if root_node:
            all_nodes.append(root_node)
            # 遞迴收集所有子節點
            self._collect_child_nodes(root_node_id, all_nodes)
        return all_nodes
    
    def _collect_child_nodes(self, node_id: str, collected_nodes: List) -> None:
        """
        遞迴收集所有子節點
        
        Args:
            node_id: 節點 ID
            collected_nodes: 已收集的節點列表
        """
        children = self.logic_tree_repository.find_children(node_id)
        for child in children:
            if child not in collected_nodes:
                collected_nodes.append(child)
                self._collect_child_nodes(child.id, collected_nodes)
    
    @handle_app_errors
    def execute(self, input_dto: GetStrategyDefinitionInputDTO) -> GetStrategyDefinitionOutputDTO:
        """
        執行取得策略定義流程
        
        Args:
            input_dto: 取得策略定義輸入 DTO
            
        Returns:
            GetStrategyDefinitionOutputDTO: 取得策略定義輸出 DTO
            
        Raises:
            StrategyNotFoundError: 策略不存在
        """
        logger.info(
            f"GetStrategyDefinitionUseCase.execute - "
            f"開始取得策略定義 strategy_id={input_dto.strategy_id}"
        )
        
        try:
            # 1. 讀取策略資料
            strategy = self.strategy_repository.find_by_id(input_dto.strategy_id)
            if not strategy:
                error_msg = f"找不到策略: {input_dto.strategy_id}"
                logger.error(f"GetStrategyDefinitionUseCase.execute - {error_msg}")
                raise StrategyNotFoundError(error_msg)
            
            # 2. 讀取群組
            groups = []
            if strategy.group_id:
                group = self.strategy_group_repository.find_by_id(strategy.group_id)
                if group:
                    groups.append(group)
            
            # 3. 讀取條件
            conditions = self.condition_repository.find_by_strategy_id(input_dto.strategy_id)
            
            # 4. 讀取邏輯樹
            logic_tree = []
            if strategy.root_logic_node_id:
                all_nodes = self._collect_all_nodes(strategy.root_logic_node_id)
                logic_tree = all_nodes
            
            # 5. 轉換為 DTO
            strategy_dto = self._entity_to_strategy_dto(strategy)
            groups_dto = [self._entity_to_group_dto(group) for group in groups]
            conditions_dto = [self._entity_to_condition_dto(condition) for condition in conditions]
            logic_tree_dto = [self._entity_to_node_dto(node) for node in logic_tree]
            
            logger.info(
                f"GetStrategyDefinitionUseCase.execute - "
                f"成功取得策略定義 strategy_id={input_dto.strategy_id} "
                f"groups_count={len(groups_dto)} conditions_count={len(conditions_dto)} nodes_count={len(logic_tree_dto)}"
            )
            
            return GetStrategyDefinitionOutputDTO(
                strategy=strategy_dto,
                groups=groups_dto,
                conditions=conditions_dto,
                logic_tree=logic_tree_dto
            )
            
        except DomainStrategyNotFoundError as e:
            logger.error(f"GetStrategyDefinitionUseCase.execute - DomainStrategyNotFoundError: {str(e)}")
            raise StrategyNotFoundError(f"策略不存在: {str(e)}")
        except StrategyNotFoundError:
            raise
        except Exception as e:
            logger.error(f"GetStrategyDefinitionUseCase.execute - 未預期的錯誤: {str(e)}")
            raise StrategyNotFoundError(f"取得策略定義失敗: {str(e)}")


