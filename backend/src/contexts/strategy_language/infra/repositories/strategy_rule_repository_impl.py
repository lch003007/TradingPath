"""
strategy_rule_repository_impl.py - StrategyRule Repository 實作
"""

from typing import Optional, List
from sqlalchemy.exc import IntegrityError

from src.core.db.base import BaseRepository
from src.core.db.connection import get_session
from src.contexts.strategy_language.infra.schema.strategy_rules import StrategyRules as StrategyRulesSchema
from src.contexts.strategy_language.domain.entities.strategy_rule import StrategyRule as StrategyRuleEntity
from src.contexts.strategy_language.domain.repositories.strategy_rule_repository import StrategyRuleRepository
from src.contexts.strategy_language.domain.entities.value_objects.rule_side import RuleSide
from src.core.logger.logger import logger


class SqlStrategyRuleRepository(BaseRepository[StrategyRulesSchema], StrategyRuleRepository):
    def __init__(self):
        super().__init__(StrategyRulesSchema)

    def save(self, rule: StrategyRuleEntity) -> StrategyRuleEntity:
        with get_session() as session:
            try:
                if rule.id == 0 or rule.id is None:
                    schema = self._entity_to_schema(rule)
                    schema.id = None
                    session.add(schema)
                    session.flush()
                    rule.id = schema.id
                    logger.db_info(f"Insert success table={self.table_name} id={rule.id}")
                else:
                    schema = session.query(StrategyRulesSchema).filter_by(id=rule.id).first()
                    if schema:
                        self._update_schema_from_entity(schema, rule)
                        session.flush()
                        logger.db_info(f"Update success table={self.table_name} id={rule.id}")
                    else:
                        schema = self._entity_to_schema(rule)
                        session.add(schema)
                        session.flush()
                        logger.db_info(f"Insert success table={self.table_name} id={rule.id}")
                return rule
            except IntegrityError as e:
                logger.db_error(f"Save failed table={self.table_name} id={rule.id} error={type(e).__name__}")
                raise

    def find_by_id(self, rule_id: int) -> Optional[StrategyRuleEntity]:
        with get_session() as session:
            schema = session.query(StrategyRulesSchema).filter_by(id=rule_id).first()
            if schema:
                logger.db_info(f"Fetch by id={rule_id} table={self.table_name} result=found")
                return self._schema_to_entity(schema)
            logger.db_info(f"Fetch by id={rule_id} table={self.table_name} result=not_found")
            return None

    def find_by_strategy(self, strategy_id: int) -> List[StrategyRuleEntity]:
        with get_session() as session:
            schemas = session.query(StrategyRulesSchema).filter_by(strategy_id=strategy_id).all()
            rules = [self._schema_to_entity(s) for s in schemas]
            logger.db_info(f"Query by strategy_id={strategy_id} table={self.table_name} count={len(rules)}")
            return rules

    def delete(self, rule_id: int) -> bool:
        with get_session() as session:
            try:
                schema = session.query(StrategyRulesSchema).filter_by(id=rule_id).first()
                if schema:
                    session.delete(schema)
                    session.flush()
                    logger.db_info(f"Delete success table={self.table_name} id={rule_id}")
                    return True
                logger.db_info(f"Delete failed table={self.table_name} id={rule_id} result=not_found")
                return False
            except Exception as e:
                logger.db_error(f"Delete failed table={self.table_name} id={rule_id} error={type(e).__name__}")
                raise

    def _entity_to_schema(self, rule: StrategyRuleEntity) -> StrategyRulesSchema:
        return StrategyRulesSchema(
            id=rule.id,
            strategy_id=rule.strategy_id,
            side=rule.side.value,
            expression1=rule.expression1,
            operator=rule.operator,
            expression2=rule.expression2,
            price_source=rule.price_source,
            order_pct=rule.order_pct,
            sell_pct=rule.sell_pct,
        )

    def _schema_to_entity(self, schema: StrategyRulesSchema) -> StrategyRuleEntity:
        return StrategyRuleEntity(
            id=schema.id,
            strategy_id=schema.strategy_id,
            side=RuleSide.from_str(schema.side),
            expression1=schema.expression1,
            operator=schema.operator,
            expression2=schema.expression2,
            price_source=schema.price_source,
            order_pct=schema.order_pct,
            sell_pct=schema.sell_pct,
        )

    def _update_schema_from_entity(self, schema: StrategyRulesSchema, rule: StrategyRuleEntity):
        schema.strategy_id = rule.strategy_id
        schema.side = rule.side.value
        schema.expression1 = rule.expression1
        schema.operator = rule.operator
        schema.expression2 = rule.expression2
        schema.price_source = rule.price_source
        schema.order_pct = rule.order_pct
        schema.sell_pct = rule.sell_pct

