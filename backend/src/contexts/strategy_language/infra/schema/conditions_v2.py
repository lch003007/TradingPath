"""
conditions_v2.py - 新版 Condition ORM
"""

from sqlalchemy import Column, Integer, String, DateTime
from src.core.db.connection import Base
from datetime import datetime


class Conditions(Base):
    __tablename__ = "conditions"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String, nullable=False)
    left_expression = Column(String, nullable=False)
    operator = Column(String, nullable=False)
    right_expression = Column(String, nullable=False)
    deleted_at = Column(DateTime, nullable=True)

    def __repr__(self):
        return f"<Conditions(id={self.id}, name='{self.name}', operator='{self.operator}')>"

