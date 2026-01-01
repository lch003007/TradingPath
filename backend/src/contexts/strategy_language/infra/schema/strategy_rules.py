"""
strategy_rules.py - StrategyRules ORM 模型
"""

from sqlalchemy import Column, Integer, String, Float
from src.core.db.connection import Base


class StrategyRules(Base):
    __tablename__ = "strategy_rules"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    strategy_id = Column(Integer, index=True, nullable=False)
    side = Column(String, nullable=False)  # BUY/SELL
    expression1 = Column(String, nullable=False)
    operator = Column(String, nullable=False)
    expression2 = Column(String, nullable=False)
    price_source = Column(String, nullable=False, default="open")
    order_pct = Column(Float, nullable=True)
    sell_pct = Column(Float, nullable=True)

    def __repr__(self):
        return f"<StrategyRules(id={self.id}, strategy_id={self.strategy_id}, side={self.side})>"

