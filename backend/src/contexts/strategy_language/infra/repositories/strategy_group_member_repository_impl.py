"""
strategy_group_member_repository_impl.py - 群組與策略關聯 Repository 實作
"""

from typing import List
from sqlalchemy.exc import IntegrityError

from src.core.db.base import BaseRepository
from src.core.db.connection import get_session
from src.contexts.strategy_language.infra.schema.strategy_group_members import StrategyGroupMembers as StrategyGroupMembersSchema
from src.contexts.strategy_language.domain.entities.strategy_group_member import StrategyGroupMember
from src.contexts.strategy_language.domain.repositories.strategy_group_member_repository import StrategyGroupMemberRepository
from src.core.logger.logger import logger


class SqlStrategyGroupMemberRepository(BaseRepository[StrategyGroupMembersSchema], StrategyGroupMemberRepository):
    def __init__(self):
        super().__init__(StrategyGroupMembersSchema)

    def add_member(self, group_id: int, strategy_id: int) -> StrategyGroupMember:
        entity = StrategyGroupMember.create(group_id, strategy_id)
        with get_session() as session:
            try:
                schema = StrategyGroupMembersSchema(group_id=entity.group_id, strategy_id=entity.strategy_id)
                session.add(schema)
                session.flush()
                logger.db_info(f"Insert success table={self.table_name} group_id={group_id} strategy_id={strategy_id}")
                return entity
            except IntegrityError as e:
                logger.db_warn(f"Insert duplicate table={self.table_name} group_id={group_id} strategy_id={strategy_id}")
                return entity
            except Exception as e:
                logger.db_error(f"Insert failed table={self.table_name} group_id={group_id} strategy_id={strategy_id} error={type(e).__name__}")
                raise

    def remove_member(self, group_id: int, strategy_id: int) -> bool:
        with get_session() as session:
            schema = session.query(StrategyGroupMembersSchema).filter_by(group_id=group_id, strategy_id=strategy_id).first()
            if not schema:
                logger.db_info(f"Delete not found table={self.table_name} group_id={group_id} strategy_id={strategy_id}")
                return False
            session.delete(schema)
            session.flush()
            logger.db_info(f"Delete success table={self.table_name} group_id={group_id} strategy_id={strategy_id}")
            return True

    def find_by_group(self, group_id: int) -> List[StrategyGroupMember]:
        with get_session() as session:
            schemas = session.query(StrategyGroupMembersSchema).filter_by(group_id=group_id).all()
            logger.db_info(f"Query by group table={self.table_name} group_id={group_id} count={len(schemas)}")
            return [StrategyGroupMember(group_id=s.group_id, strategy_id=s.strategy_id) for s in schemas]

    def find_by_strategy(self, strategy_id: int) -> List[StrategyGroupMember]:
        with get_session() as session:
            schemas = session.query(StrategyGroupMembersSchema).filter_by(strategy_id=strategy_id).all()
            logger.db_info(f"Query by strategy table={self.table_name} strategy_id={strategy_id} count={len(schemas)}")
            return [StrategyGroupMember(group_id=s.group_id, strategy_id=s.strategy_id) for s in schemas]

