"""
condition_repository_impl.py - Condition Repository 實作
使用 SQLAlchemy 實作 ConditionRepository 介面
"""

from typing import Optional, List
from sqlalchemy.exc import IntegrityError

from src.core.db.base import BaseRepository
from src.core.db.connection import get_session
from src.contexts.strategy_language.infra.schema.strategy_conditions import StrategyConditions as StrategyConditionsSchema
from src.contexts.strategy_language.domain.entities.strategy_condition import StrategyCondition as StrategyConditionEntity
from src.contexts.strategy_language.domain.entities.value_objects.strategy_operator import StrategyOperator
from src.contexts.strategy_language.domain.entities.value_objects.strategy_operand import StrategyOperand, OperandType
from src.contexts.strategy_language.domain.repositories.condition_repository import ConditionRepository
from src.core.logger.logger import logger


class SqlConditionRepository(BaseRepository[StrategyConditionsSchema], ConditionRepository):
    """
    Condition Repository 實作
    
    繼承 BaseRepository 和實作 ConditionRepository 介面
    負責 StrategyCondition 實體的資料存取
    """
    
    def __init__(self):
        """初始化 Condition Repository"""
        super().__init__(StrategyConditionsSchema)
    
    def save(self, condition: StrategyConditionEntity) -> StrategyConditionEntity:
        """
        儲存策略條件
        
        Args:
            condition: 要儲存的策略條件實體
            
        Returns:
            儲存後的策略條件實體（包含自動生成的 id）
        """
        with get_session() as session:
            try:
                # 如果 id 為 0 或 None，表示新實體，需要插入
                if condition.id == 0 or condition.id is None:
                    condition_schema = self._entity_to_schema(condition)
                    # 設置 id 為 None，讓資料庫自動生成
                    condition_schema.id = None
                    session.add(condition_schema)
                    session.flush()
                    # 更新實體的 id 為資料庫生成的值
                    condition.id = condition_schema.id
                    logger.db_info(f"Insert success table={self.table_name} id={condition.id}")
                else:
                    # 嘗試查詢現有條件
                    condition_schema = session.query(StrategyConditionsSchema).filter_by(id=condition.id).first()
                    
                    if condition_schema:
                        # 更新現有條件
                        self._update_schema_from_entity(condition_schema, condition)
                        session.flush()
                        logger.db_info(f"Update success table={self.table_name} id={condition.id}")
                    else:
                        # 如果不存在但 id 不為 0，則插入（可能是在其他 session 中創建的）
                        condition_schema = self._entity_to_schema(condition)
                        session.add(condition_schema)
                        session.flush()
                        logger.db_info(f"Insert success table={self.table_name} id={condition.id}")
                
                return condition
                
            except IntegrityError as e:
                logger.db_error(f"Save failed table={self.table_name} id={condition.id} error={type(e).__name__}")
                raise
    
    def find_by_id(self, condition_id: int) -> Optional[StrategyConditionEntity]:
        """
        根據 ID 查詢策略條件
        
        Args:
            condition_id: 條件 ID（整數）
            
        Returns:
            策略條件實體，如果不存在則返回 None
        """
        with get_session() as session:
            condition_schema = session.query(StrategyConditionsSchema).filter_by(id=condition_id).first()
            
            if condition_schema:
                logger.db_info(f"Fetch by id={condition_id} table={self.table_name} result=found")
                return self._schema_to_entity(condition_schema)
            else:
                logger.db_info(f"Fetch by id={condition_id} table={self.table_name} result=not_found")
                return None
    
    def find_by_strategy_id(self, strategy_id: int) -> List[StrategyConditionEntity]:
        """
        根據策略 ID 查詢策略條件列表
        
        Args:
            strategy_id: 策略 ID（整數）
            
        Returns:
            策略條件實體列表
        """
        with get_session() as session:
            condition_schemas = session.query(StrategyConditionsSchema).filter_by(strategy_id=strategy_id).all()
            conditions = [self._schema_to_entity(schema) for schema in condition_schemas]
            
            logger.db_info(f"Query by strategy_id={strategy_id} table={self.table_name} count={len(conditions)}")
            return conditions
    
    def find_by_logic_node_id(self, logic_node_id: int) -> Optional[StrategyConditionEntity]:
        """
        根據邏輯樹節點 ID 查詢策略條件
        
        Args:
            logic_node_id: 邏輯樹節點 ID（整數）
            
        Returns:
            策略條件實體，如果不存在則返回 None
        """
        with get_session() as session:
            condition_schema = session.query(StrategyConditionsSchema).filter_by(logic_node_id=logic_node_id).first()
            
            if condition_schema:
                logger.db_info(f"Fetch by logic_node_id={logic_node_id} table={self.table_name} result=found")
                return self._schema_to_entity(condition_schema)
            else:
                logger.db_info(f"Fetch by logic_node_id={logic_node_id} table={self.table_name} result=not_found")
                return None
    
    def delete(self, condition_id: int) -> bool:
        """
        刪除策略條件
        
        Args:
            condition_id: 條件 ID（整數）
            
        Returns:
            是否刪除成功
        """
        with get_session() as session:
            try:
                condition_schema = session.query(StrategyConditionsSchema).filter_by(id=condition_id).first()
                
                if condition_schema:
                    session.delete(condition_schema)
                    session.flush()
                    logger.db_info(f"Delete success table={self.table_name} id={condition_id}")
                    return True
                else:
                    logger.db_info(f"Delete failed table={self.table_name} id={condition_id} result=not_found")
                    return False
                    
            except Exception as e:
                logger.db_error(f"Delete failed table={self.table_name} id={condition_id} error={type(e).__name__}")
                raise
    
    def _entity_to_schema(self, condition: StrategyConditionEntity) -> StrategyConditionsSchema:
        """
        將 Domain 實體轉換為 ORM Schema
        
        Args:
            condition: Domain 實體
            
        Returns:
            ORM Schema
        """
        return StrategyConditionsSchema(
            id=condition.id,
            strategy_id=condition.strategy_id,
            operator_code=condition.operator.code,
            left_type=condition.left_operand.type.value,
            left_value=condition.left_operand.value,
            right_type=condition.right_operand.type.value,
            right_value=condition.right_operand.value,
            logic_node_id=condition.logic_node_id
        )
    
    def _schema_to_entity(self, condition_schema: StrategyConditionsSchema) -> StrategyConditionEntity:
        """
        將 ORM Schema 轉換為 Domain 實體
        
        Args:
            condition_schema: ORM Schema
            
        Returns:
            Domain 實體
        """
        # 重建 StrategyOperator
        operator = StrategyOperator(
            code=condition_schema.operator_code,
            symbol=self._get_operator_symbol(condition_schema.operator_code),
            description=self._get_operator_description(condition_schema.operator_code)
        )
        
        # 重建 StrategyOperand
        left_operand = StrategyOperand(
            type=OperandType(condition_schema.left_type),
            value=condition_schema.left_value
        )
        
        right_operand = StrategyOperand(
            type=OperandType(condition_schema.right_type),
            value=condition_schema.right_value
        )
        
        return StrategyConditionEntity(
            id=condition_schema.id,
            strategy_id=condition_schema.strategy_id,
            operator=operator,
            left_operand=left_operand,
            right_operand=right_operand,
            logic_node_id=condition_schema.logic_node_id
        )
    
    def _update_schema_from_entity(self, condition_schema: StrategyConditionsSchema, condition: StrategyConditionEntity) -> None:
        """
        更新 ORM Schema 的資料
        
        Args:
            condition_schema: ORM Schema
            condition: Domain 實體
        """
        condition_schema.strategy_id = condition.strategy_id
        condition_schema.operator_code = condition.operator.code
        condition_schema.left_type = condition.left_operand.type.value
        condition_schema.left_value = condition.left_operand.value
        condition_schema.right_type = condition.right_operand.type.value
        condition_schema.right_value = condition.right_operand.value
        condition_schema.logic_node_id = condition.logic_node_id
    
    def _get_operator_symbol(self, code: str) -> str:
        """根據運算子代碼獲取符號"""
        symbol_map = {
            "GT": ">", "GTE": ">=", "LT": "<", "LTE": "<=", "EQ": "==", "NEQ": "!=",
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





