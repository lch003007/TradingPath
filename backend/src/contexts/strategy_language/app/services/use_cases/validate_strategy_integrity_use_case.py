"""
validate_strategy_integrity_use_case.py - 驗證策略完整性 Use Case
實作驗證策略完整性的業務邏輯
"""

from typing import List
from src.contexts.strategy_language.app.dtos.validate_strategy_integrity_dto import (
    ValidateStrategyIntegrityInputDTO,
    ValidateStrategyIntegrityOutputDTO,
)
from src.contexts.strategy_language.app.errors import StrategyIntegrityValidationError
from src.contexts.strategy_language.domain.repositories.strategy_repository import StrategyRepository
from src.contexts.strategy_language.domain.repositories.logic_tree_repository import LogicTreeRepository
from src.contexts.strategy_language.domain.repositories.condition_repository import ConditionRepository
from src.contexts.strategy_language.domain.errors import StrategyIntegrityError
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class ValidateStrategyIntegrityUseCase:
    """
    驗證策略完整性 Use Case
    
    流程：
    1. 由 path 取得 strategyId
    2. 讀取策略、邏輯樹、條件
    3. 驗證 operator、operand 合法性
    4. 驗證邏輯樹結構
    5. 回傳結果
    
    錯誤：
    - StrategyIntegrityValidationError: 策略完整性驗證失敗
    """
    
    def __init__(
        self,
        strategy_repository: StrategyRepository,
        logic_tree_repository: LogicTreeRepository,
        condition_repository: ConditionRepository
    ):
        """
        初始化 ValidateStrategyIntegrityUseCase
        
        Args:
            strategy_repository: 策略儲存庫
            logic_tree_repository: 邏輯樹儲存庫
            condition_repository: 條件儲存庫
        """
        self.strategy_repository = strategy_repository
        self.logic_tree_repository = logic_tree_repository
        self.condition_repository = condition_repository
    
    def _validate_strategy(self, strategy_id: str) -> List[str]:
        """
        驗證策略完整性
        
        Args:
            strategy_id: 策略 ID
            
        Returns:
            List[str]: 驗證錯誤訊息列表（空列表表示驗證通過）
        """
        errors = []
        
        # 1. 讀取策略
        strategy = self.strategy_repository.find_by_id(strategy_id)
        if not strategy:
            errors.append(f"找不到策略: {strategy_id}")
            return errors
        
        # 2. 讀取邏輯樹根節點
        root_nodes = self.logic_tree_repository.find_root_nodes(strategy_id)
        if not root_nodes:
            errors.append(f"策略 {strategy_id} 沒有根節點")
        elif len(root_nodes) > 1:
            errors.append(f"策略 {strategy_id} 有多個根節點")
        else:
            root_node = root_nodes[0]
            if root_node.id != strategy.root_logic_node_id:
                errors.append(f"策略根節點 ID 不一致: 策略中為 {strategy.root_logic_node_id}，實際為 {root_node.id}")
        
        # 3. 讀取所有條件
        conditions = self.condition_repository.find_by_strategy_id(strategy_id)
        
        # 4. 驗證條件
        for condition in conditions:
            # 驗證運算子
            if not condition.operator:
                errors.append(f"條件 {condition.id} 缺少運算子")
            
            # 驗證運算元
            if not condition.left_operand:
                errors.append(f"條件 {condition.id} 缺少左運算元")
            if not condition.right_operand:
                errors.append(f"條件 {condition.id} 缺少右運算元")
            
            # 驗證邏輯節點關聯
            if condition.logic_node_id:
                node = self.logic_tree_repository.find_by_id(condition.logic_node_id)
                if not node:
                    errors.append(f"條件 {condition.id} 關聯的邏輯節點 {condition.logic_node_id} 不存在")
        
        # 5. 驗證邏輯樹結構
        all_nodes = []
        if root_nodes:
            root_node = root_nodes[0]
            all_nodes.append(root_node)
            # 遞迴收集所有子節點
            self._collect_child_nodes(root_node.id, all_nodes)
        
        # 驗證節點之間的關聯
        node_ids = {node.id for node in all_nodes}
        for node in all_nodes:
            if node.parent_id and node.parent_id not in node_ids:
                errors.append(f"節點 {node.id} 的父節點 {node.parent_id} 不存在")
            for child_id in node.children_ids:
                if child_id not in node_ids:
                    errors.append(f"節點 {node.id} 的子節點 {child_id} 不存在")
        
        return errors
    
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
    def execute(
        self,
        input_dto: ValidateStrategyIntegrityInputDTO,
        strategy_id: str
    ) -> ValidateStrategyIntegrityOutputDTO:
        """
        執行驗證策略完整性流程
        
        Args:
            input_dto: 驗證策略完整性輸入 DTO
            strategy_id: 策略 ID（從路徑參數取得）
            
        Returns:
            ValidateStrategyIntegrityOutputDTO: 驗證策略完整性輸出 DTO
            
        Raises:
            StrategyIntegrityValidationError: 策略完整性驗證失敗
        """
        logger.info(
            f"ValidateStrategyIntegrityUseCase.execute - "
            f"開始驗證策略完整性 strategy_id={strategy_id}"
        )
        
        try:
            # 驗證策略完整性
            errors = self._validate_strategy(strategy_id)
            
            if errors:
                error_message = "; ".join(errors)
                logger.warning(
                    f"ValidateStrategyIntegrityUseCase.execute - "
                    f"策略完整性驗證失敗 strategy_id={strategy_id} errors={len(errors)}"
                )
                return ValidateStrategyIntegrityOutputDTO(
                    is_valid=False,
                    message=error_message
                )
            else:
                logger.info(
                    f"ValidateStrategyIntegrityUseCase.execute - "
                    f"策略完整性驗證通過 strategy_id={strategy_id}"
                )
                return ValidateStrategyIntegrityOutputDTO(
                    is_valid=True,
                    message="策略完整性驗證通過"
                )
            
        except StrategyIntegrityError as e:
            logger.error(f"ValidateStrategyIntegrityUseCase.execute - StrategyIntegrityError: {str(e)}")
            raise StrategyIntegrityValidationError(f"策略完整性驗證失敗: {str(e)}")
        except Exception as e:
            logger.error(f"ValidateStrategyIntegrityUseCase.execute - 未預期的錯誤: {str(e)}")
            raise StrategyIntegrityValidationError(f"驗證策略完整性失敗: {str(e)}")


