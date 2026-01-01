"""
strategy_group_members.py - 群組與策略關聯表 ORM
"""

from sqlalchemy import Column, Integer, UniqueConstraint
from src.core.db.connection import Base


class StrategyGroupMembers(Base):
    __tablename__ = "strategy_group_members"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    group_id = Column(Integer, nullable=False, index=True)
    strategy_id = Column(Integer, nullable=False, index=True)

    __table_args__ = (
        UniqueConstraint("group_id", "strategy_id", name="uq_group_strategy"),
    )

    def __repr__(self):
        return f"<StrategyGroupMembers(id={self.id}, group_id={self.group_id}, strategy_id={self.strategy_id})>"

