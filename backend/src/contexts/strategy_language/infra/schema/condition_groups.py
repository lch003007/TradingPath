"""
condition_groups.py - ConditionGroup ORM
"""

from sqlalchemy import Column, Integer, String, DateTime
from src.core.db.connection import Base


class ConditionGroups(Base):
    __tablename__ = "condition_groups"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String, nullable=False)
    conditions_logic = Column(String, nullable=False)
    deleted_at = Column(DateTime, nullable=True)

    def __repr__(self):
        return f"<ConditionGroups(id={self.id}, name='{self.name}', logic='{self.conditions_logic}')>"

