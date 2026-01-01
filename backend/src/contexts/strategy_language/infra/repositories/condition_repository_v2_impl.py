"""
condition_repository_v2_impl.py - ConditionRepositoryV2 實作
"""

from typing import List, Optional
from datetime import datetime
from sqlalchemy.exc import IntegrityError

from src.core.db.base import BaseRepository
from src.core.db.connection import get_session
from src.contexts.strategy_language.infra.schema.conditions_v2 import Conditions as ConditionsSchema
from src.contexts.strategy_language.domain.entities.condition import Condition
from src.contexts.strategy_language.domain.repositories.condition_repository_v2 import ConditionRepositoryV2
from src.core.logger.logger import logger


class SqlConditionRepositoryV2(BaseRepository[ConditionsSchema], ConditionRepositoryV2):
    def __init__(self):
        super().__init__(ConditionsSchema)

    def save(self, condition: Condition) -> Condition:
        with get_session() as session:
            try:
                if condition.id == 0 or condition.id is None:
                    schema = self._entity_to_schema(condition)
                    schema.id = None
                    session.add(schema)
                    session.flush()
                    condition.id = schema.id
                    logger.db_info(f"Insert success table={self.table_name} id={condition.id}")
                else:
                    schema = session.query(ConditionsSchema).filter_by(id=condition.id).first()
                    if schema:
                        self._update_schema_from_entity(schema, condition)
                        session.flush()
                        logger.db_info(f"Update success table={self.table_name} id={condition.id}")
                    else:
                        schema = self._entity_to_schema(condition)
                        session.add(schema)
                        session.flush()
                        logger.db_info(f"Insert success table={self.table_name} id={condition.id}")
                return condition
            except IntegrityError as e:
                logger.db_error(f"Save failed table={self.table_name} id={condition.id} error={type(e).__name__}")
                raise

    def find_by_id(self, condition_id: int) -> Optional[Condition]:
        with get_session() as session:
            schema = session.query(ConditionsSchema).filter_by(id=condition_id, deleted_at=None).first()
            if schema:
                return self._schema_to_entity(schema)
            return None

    def find_all(self) -> List[Condition]:
        with get_session() as session:
            schemas = session.query(ConditionsSchema).filter_by(deleted_at=None).all()
            return [self._schema_to_entity(s) for s in schemas]

    def soft_delete(self, condition_id: int) -> bool:
        with get_session() as session:
            schema = session.query(ConditionsSchema).filter_by(id=condition_id).first()
            if not schema:
                return False
            schema.deleted_at = datetime.utcnow()
            session.flush()
            logger.db_info(f"Soft delete table={self.table_name} id={condition_id}")
            return True

    def _entity_to_schema(self, entity: Condition) -> ConditionsSchema:
        return ConditionsSchema(
            id=entity.id,
            name=entity.name,
            left_expression=entity.left_expression,
            operator=entity.operator,
            right_expression=entity.right_expression,
            deleted_at=entity.deleted_at,
        )

    def _schema_to_entity(self, schema: ConditionsSchema) -> Condition:
        return Condition(
            id=schema.id,
            name=schema.name,
            left_expression=schema.left_expression,
            operator=schema.operator,
            right_expression=schema.right_expression,
            deleted_at=schema.deleted_at.isoformat() if schema.deleted_at else None,
        )

    def _update_schema_from_entity(self, schema: ConditionsSchema, entity: Condition):
        schema.name = entity.name
        schema.left_expression = entity.left_expression
        schema.operator = entity.operator
        schema.right_expression = entity.right_expression
        schema.deleted_at = entity.deleted_at

