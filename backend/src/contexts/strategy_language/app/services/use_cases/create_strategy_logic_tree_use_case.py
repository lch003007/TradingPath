"""
create_strategy_logic_tree_use_case.py - 建立策略邏輯樹 Use Case
實作建立策略邏輯樹的業務邏輯
"""

from typing import List, Optional
from src.contexts.strategy_language.app.dtos.create_strategy_logic_tree_dto import (
    CreateStrategyLogicTreeInputDTO,
    CreateStrategyLogicTreeOutputDTO,
)
from src.contexts.strategy_language.app.errors import StrategyLogicTreeError
from src.contexts.strategy_language.domain.repositories.logic_tree_repository import LogicTreeRepository
from src.contexts.strategy_language.domain.entities.value_objects.logic_tree_node import LogicTreeNode
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class CreateStrategyLogicTreeUseCase:
    """
    建立策略邏輯樹 Use Case
    
    流程：
    1. 接收策略 ID 與邏輯樹結構
    2. 建立邏輯樹節點與條件
    3. 驗證邏輯樹父子關係
    4. 儲存邏輯樹與條件
    5. 回傳 root node id
    
    錯誤：
    - StrategyLogicTreeError: 邏輯樹建立失敗
    """
    
    def __init__(self, logic_tree_repository: LogicTreeRepository):
        """
        初始化 CreateStrategyLogicTreeUseCase
        
        Args:
            logic_tree_repository: 邏輯樹儲存庫
        """
        self.logic_tree_repository = logic_tree_repository
    
    def _validate_logic_tree_structure(self, nodes: List[LogicTreeNode]) -> Optional[str]:
        """
        驗證邏輯樹結構並找出根節點
        
        Args:
            nodes: 邏輯樹節點列表
            
        Returns:
            根節點 ID，如果找不到則返回 None
            
        Raises:
            StrategyLogicTreeError: 邏輯樹結構不合法
        """
        if not nodes:
            raise StrategyLogicTreeError("邏輯樹節點列表不能為空")
        
        # 找出根節點（parent_id 為 None）
        root_nodes = [node for node in nodes if node.is_root()]
        
        if len(root_nodes) == 0:
            raise StrategyLogicTreeError("邏輯樹必須至少有一個根節點")
        
        if len(root_nodes) > 1:
            raise StrategyLogicTreeError("邏輯樹只能有一個根節點")
        
        root_node = root_nodes[0]
        
        # 驗證父子關係
        node_ids = {node.id for node in nodes}
        for node in nodes:
            # 驗證父節點存在（如果 parent_id 不為 None）
            if node.parent_id is not None and node.parent_id not in node_ids:
                raise StrategyLogicTreeError(f"節點 {node.id} 的父節點 {node.parent_id} 不存在")
            
            # 驗證子節點存在
            for child_id in node.children_ids:
                if child_id not in node_ids:
                    raise StrategyLogicTreeError(f"節點 {node.id} 的子節點 {child_id} 不存在")
        
        return root_node.id
    
    def _dto_to_entity(self, node_dto) -> LogicTreeNode:
        """
        將 DTO 轉換為 Domain Entity
        
        Args:
            node_dto: 邏輯樹節點 DTO
            
        Returns:
            LogicTreeNode: 邏輯樹節點實體
        """
        return LogicTreeNode(
            id=node_dto.id,
            parent_id=node_dto.parent_id,
            children_ids=node_dto.children_ids,
            condition_id=node_dto.condition_id
        )
    
    @handle_app_errors
    def execute(self, input_dto: CreateStrategyLogicTreeInputDTO) -> CreateStrategyLogicTreeOutputDTO:
        """
        執行建立策略邏輯樹流程
        
        Args:
            input_dto: 建立策略邏輯樹輸入 DTO
            
        Returns:
            CreateStrategyLogicTreeOutputDTO: 建立策略邏輯樹輸出 DTO
            
        Raises:
            StrategyLogicTreeError: 邏輯樹建立失敗
        """
        logger.info(
            f"CreateStrategyLogicTreeUseCase.execute - "
            f"開始建立邏輯樹 strategy_id={input_dto.strategy_id} nodes_count={len(input_dto.logic_tree)}"
        )
        
        try:
            # 1. 轉換 DTO 為 Domain Entity
            nodes = [self._dto_to_entity(node_dto) for node_dto in input_dto.logic_tree]
            
            # 2. 驗證邏輯樹結構
            root_node_id = self._validate_logic_tree_structure(nodes)
            
            # 3. 儲存所有節點
            saved_nodes = []
            for node in nodes:
                try:
                    saved_node = self.logic_tree_repository.save(node)
                    saved_nodes.append(saved_node)
                    logger.info(
                        f"CreateStrategyLogicTreeUseCase.execute - "
                        f"已儲存節點 node_id={node.id}"
                    )
                except Exception as e:
                    logger.error(
                        f"CreateStrategyLogicTreeUseCase.execute - "
                        f"儲存節點 {node.id} 時發生錯誤: {str(e)}"
                    )
                    raise StrategyLogicTreeError(f"儲存節點 {node.id} 失敗: {str(e)}")
            
            logger.info(
                f"CreateStrategyLogicTreeUseCase.execute - "
                f"成功建立邏輯樹 strategy_id={input_dto.strategy_id} root_node_id={root_node_id} nodes_count={len(saved_nodes)}"
            )
            
            return CreateStrategyLogicTreeOutputDTO(
                success=True,
                root_logic_node_id=root_node_id
            )
            
        except StrategyLogicTreeError:
            raise
        except Exception as e:
            logger.error(f"CreateStrategyLogicTreeUseCase.execute - 未預期的錯誤: {str(e)}")
            raise StrategyLogicTreeError(f"建立邏輯樹失敗: {str(e)}")


