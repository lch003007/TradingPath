"""
logic_tree_repository_impl.py - LogicTree Repository 實作
使用 SQLAlchemy 實作 LogicTreeRepository 介面
"""

from typing import Optional, List
from sqlalchemy.exc import IntegrityError

from src.core.db.base import BaseRepository
from src.core.db.connection import get_session
from src.contexts.strategy_language.infra.schema.logic_tree_nodes import LogicTreeNodes as LogicTreeNodesSchema
from src.contexts.strategy_language.domain.entities.value_objects.logic_tree_node import LogicTreeNode as LogicTreeNodeEntity
from src.contexts.strategy_language.domain.repositories.logic_tree_repository import LogicTreeRepository
from src.core.logger.logger import logger


class SqlLogicTreeRepository(BaseRepository[LogicTreeNodesSchema], LogicTreeRepository):
    """
    LogicTree Repository 實作
    
    繼承 BaseRepository 和實作 LogicTreeRepository 介面
    負責 LogicTreeNode 實體的資料存取
    """
    
    def __init__(self):
        """初始化 LogicTree Repository"""
        super().__init__(LogicTreeNodesSchema)
    
    def save(self, node: LogicTreeNodeEntity) -> LogicTreeNodeEntity:
        """
        儲存邏輯樹節點
        
        注意：LogicTreeNode 是 frozen dataclass（不可變），所以這裡需要創建新的實體
        
        Args:
            node: 要儲存的邏輯樹節點實體
            
        Returns:
            儲存後的邏輯樹節點實體（包含自動生成的 id）
        """
        with get_session() as session:
            try:
                # LogicTreeNode 是 frozen dataclass，需要通過查找或創建來處理
                # 由於是 frozen，我們需要檢查 id 是否為 0 來決定是插入還是更新
                existing_schema = None
                if node.id != 0 and node.id is not None:
                    existing_schema = session.query(LogicTreeNodesSchema).filter_by(id=node.id).first()
                
                if existing_schema:
                    # 更新現有節點（由於 frozen，實際上需要創建新實體）
                    self._update_schema_from_entity(existing_schema, node)
                    session.flush()
                    # 由於 frozen dataclass，返回時需要創建新的實體
                    updated_node = LogicTreeNodeEntity(
                        id=existing_schema.id,
                        parent_id=existing_schema.parent_id,
                        children_ids=existing_schema.children_ids or [],
                        condition_id=existing_schema.condition_id,
                        aggregation=existing_schema.aggregation or "AND",
                    )
                    logger.db_info(f"Update success table={self.table_name} id={updated_node.id}")
                    return updated_node
                else:
                    # 新增節點
                    node_schema = self._entity_to_schema(node)
                    # 設置 id 為 None，讓資料庫自動生成
                    node_schema.id = None
                    session.add(node_schema)
                    session.flush()
                    # 創建新的實體（frozen dataclass）
                    new_node = LogicTreeNodeEntity(
                        id=node_schema.id,
                        parent_id=node_schema.parent_id,
                        children_ids=node_schema.children_ids or [],
                        condition_id=node_schema.condition_id,
                        aggregation=node_schema.aggregation or "AND",
                    )
                    logger.db_info(f"Insert success table={self.table_name} id={new_node.id}")
                    return new_node
                
            except IntegrityError as e:
                logger.db_error(f"Save failed table={self.table_name} id={node.id} error={type(e).__name__}")
                raise
    
    def find_by_id(self, node_id: int) -> Optional[LogicTreeNodeEntity]:
        """
        根據 ID 查詢邏輯樹節點
        
        Args:
            node_id: 節點 ID（整數）
            
        Returns:
            邏輯樹節點實體，如果不存在則返回 None
        """
        with get_session() as session:
            node_schema = session.query(LogicTreeNodesSchema).filter_by(id=node_id).first()
            
            if node_schema:
                logger.db_info(f"Fetch by id={node_id} table={self.table_name} result=found")
                return self._schema_to_entity(node_schema)
            else:
                logger.db_info(f"Fetch by id={node_id} table={self.table_name} result=not_found")
                return None
    
    def find_by_parent_id(self, parent_id: int) -> List[LogicTreeNodeEntity]:
        """
        根據父節點 ID 查詢子節點列表
        
        Args:
            parent_id: 父節點 ID（整數）
            
        Returns:
            子節點實體列表
        """
        with get_session() as session:
            node_schemas = session.query(LogicTreeNodesSchema).filter_by(parent_id=parent_id).all()
            nodes = [self._schema_to_entity(schema) for schema in node_schemas]
            
            logger.db_info(f"Query by parent_id={parent_id} table={self.table_name} count={len(nodes)}")
            return nodes
    
    def find_children(self, node_id: int) -> List[LogicTreeNodeEntity]:
        """
        查詢指定節點的所有直接子節點
        
        Args:
            node_id: 父節點 ID（整數）
            
        Returns:
            直接子節點實體列表
        """
        # 先找到該節點，然後從其 children_ids 中獲取子節點 ID 列表
        node = self.find_by_id(node_id)
        if not node:
            return []
        
        # 根據 children_ids 查詢子節點
        children = []
        for child_id in node.children_ids:
            child = self.find_by_id(child_id)
            if child:
                children.append(child)
        
        logger.db_info(f"Query children of node_id={node_id} table={self.table_name} count={len(children)}")
        return children
    
    def find_root_nodes(self, strategy_id: int) -> List[LogicTreeNodeEntity]:
        """
        查詢策略的所有根節點
        
        注意：根據業務邏輯，每個策略只有一個根節點（通過 Strategy.root_logic_node_id 關聯）
        此方法通過查詢 Strategy 表來找到根節點
        
        Args:
            strategy_id: 策略 ID（整數）
            
        Returns:
            根節點實體列表（通常只有一個）
        """
        from src.contexts.strategy_language.infra.schema.strategies import Strategies as StrategiesSchema
        
        with get_session() as session:
            # 先查詢策略，獲取 root_logic_node_id
            strategy_schema = session.query(StrategiesSchema).filter_by(id=strategy_id).first()
            
            if not strategy_schema or not strategy_schema.root_logic_node_id:
                logger.db_info(f"Query root nodes for strategy_id={strategy_id} table={self.table_name} result=not_found")
                return []
            
            # 查詢根節點（parent_id 為 None 的節點）
            root_node = self.find_by_id(strategy_schema.root_logic_node_id)
            
            if root_node and root_node.is_root():
                logger.db_info(f"Query root nodes for strategy_id={strategy_id} table={self.table_name} count=1")
                return [root_node]
            else:
                logger.db_info(f"Query root nodes for strategy_id={strategy_id} table={self.table_name} result=not_found")
                return []
    
    def delete(self, node_id: int) -> bool:
        """
        刪除邏輯樹節點
        
        Args:
            node_id: 節點 ID（整數）
            
        Returns:
            是否刪除成功
        """
        with get_session() as session:
            try:
                node_schema = session.query(LogicTreeNodesSchema).filter_by(id=node_id).first()
                
                if node_schema:
                    session.delete(node_schema)
                    session.flush()
                    logger.db_info(f"Delete success table={self.table_name} id={node_id}")
                    return True
                else:
                    logger.db_info(f"Delete failed table={self.table_name} id={node_id} result=not_found")
                    return False
                    
            except Exception as e:
                logger.db_error(f"Delete failed table={self.table_name} id={node_id} error={type(e).__name__}")
                raise
    
    def _entity_to_schema(self, node: LogicTreeNodeEntity) -> LogicTreeNodesSchema:
        """
        將 Domain 實體轉換為 ORM Schema
        
        Args:
            node: Domain 實體
            
        Returns:
            ORM Schema
        """
        return LogicTreeNodesSchema(
            id=node.id,
            parent_id=node.parent_id,
            children_ids=node.children_ids,  # JSON 欄位會自動序列化
            condition_id=node.condition_id
        )
    
    def _schema_to_entity(self, node_schema: LogicTreeNodesSchema) -> LogicTreeNodeEntity:
        """
        將 ORM Schema 轉換為 Domain 實體
        
        Args:
            node_schema: ORM Schema
            
        Returns:
            Domain 實體
        """
        return LogicTreeNodeEntity(
            id=node_schema.id,
            parent_id=node_schema.parent_id,
            children_ids=node_schema.children_ids or [],  # 確保是列表
            condition_id=node_schema.condition_id,
            aggregation=node_schema.aggregation or "AND",
        )
    
    def _update_schema_from_entity(self, node_schema: LogicTreeNodesSchema, node: LogicTreeNodeEntity) -> None:
        """
        更新 ORM Schema 的資料
        
        Args:
            node_schema: ORM Schema
            node: Domain 實體
        """
        node_schema.parent_id = node.parent_id
        node_schema.children_ids = node.children_ids
        node_schema.condition_id = node.condition_id
        node_schema.aggregation = node.aggregation





