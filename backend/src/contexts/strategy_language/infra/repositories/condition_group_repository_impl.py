"""
condition_group_repository_impl.py - ConditionGroup Repository 實作
"""

from typing import List, Optional
from datetime import datetime
from sqlalchemy.exc import IntegrityError

from src.core.db.base import BaseRepository
from src.core.db.connection import get_session
from src.contexts.strategy_language.infra.schema.condition_groups import ConditionGroups as ConditionGroupsSchema
from src.contexts.strategy_language.domain.entities.condition_group import ConditionGroup
from src.contexts.strategy_language.domain.repositories.condition_group_repository import ConditionGroupRepository
from src.core.logger.logger import logger


class SqlConditionGroupRepository(BaseRepository[ConditionGroupsSchema], ConditionGroupRepository):
    def __init__(self):
        super().__init__(ConditionGroupsSchema)

    def save(self, group: ConditionGroup) -> ConditionGroup:
        with get_session() as session:
            try:
                if group.id == 0 or group.id is None:
                    schema = self._entity_to_schema(group)
                    schema.id = None
                    session.add(schema)
                    session.flush()
                    group.id = schema.id
                    logger.db_info(f"Insert success table={self.table_name} id={group.id}")
                else:
                    schema = session.query(ConditionGroupsSchema).filter_by(id=group.id).first()
                    if schema:
                        self._update_schema_from_entity(schema, group)
                        session.flush()
                        logger.db_info(f"Update success table={self.table_name} id={group.id}")
                    else:
                        schema = self._entity_to_schema(group)
                        session.add(schema)
                        session.flush()
                        logger.db_info(f"Insert success table={self.table_name} id={group.id}")
                return group
            except IntegrityError as e:
                logger.db_error(f"Save failed table={self.table_name} id={group.id} error={type(e).__name__}")
                raise

    def find_by_id(self, group_id: int) -> Optional[ConditionGroup]:
        with get_session() as session:
            schema = session.query(ConditionGroupsSchema).filter_by(id=group_id, deleted_at=None).first()
            if schema:
                return self._schema_to_entity(schema)
            return None

    def find_all(self) -> List[ConditionGroup]:
        with get_session() as session:
            schemas = session.query(ConditionGroupsSchema).filter_by(deleted_at=None).all()
            return [self._schema_to_entity(s) for s in schemas]

    def soft_delete(self, group_id: int) -> bool:
        with get_session() as session:
            schema = session.query(ConditionGroupsSchema).filter_by(id=group_id).first()
            if not schema:
                return False
            schema.deleted_at = datetime.utcnow()
            session.flush()
            logger.db_info(f"Soft delete table={self.table_name} id={group_id}")
            return True

    def _entity_to_schema(self, entity: ConditionGroup) -> ConditionGroupsSchema:
        return ConditionGroupsSchema(
            id=entity.id,
            name=entity.name,
            conditions_logic=entity.conditions_logic,
            deleted_at=entity.deleted_at,
        )

    def _schema_to_entity(self, schema: ConditionGroupsSchema) -> ConditionGroup:
        return ConditionGroup(
            id=schema.id,
            name=schema.name,
            conditions_logic=schema.conditions_logic,
            deleted_at=schema.deleted_at.isoformat() if schema.deleted_at else None,
        )

    def _update_schema_from_entity(self, schema: ConditionGroupsSchema, entity: ConditionGroup):
        schema.name = entity.name
        schema.conditions_logic = entity.conditions_logic
        schema.deleted_at = entity.deleted_at

