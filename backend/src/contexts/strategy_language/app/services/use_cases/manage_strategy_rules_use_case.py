"""
manage_strategy_rules_use_case.py - 建立/更新/刪除/查詢 策略規則
"""

from src.contexts.strategy_language.app.dtos.strategy_rule_dto import (
    CreateStrategyRuleInputDTO,
    UpdateStrategyRuleInputDTO,
    StrategyRuleDTO,
    ListStrategyRulesOutputDTO,
    DeleteStrategyRuleInputDTO,
    DeleteStrategyRuleOutputDTO,
)
from src.contexts.strategy_language.domain.repositories.strategy_rule_repository import StrategyRuleRepository
from src.contexts.strategy_language.domain.entities.strategy_rule import StrategyRule
from src.contexts.strategy_language.domain.entities.value_objects.rule_side import RuleSide
from src.contexts.strategy_language.domain.repositories.strategy_repository import StrategyRepository
from src.shared.decorators import handle_app_errors
from src.core.logger.logger import logger


class ManageStrategyRulesUseCase:
    def __init__(
        self,
        rule_repository: StrategyRuleRepository,
        strategy_repository: StrategyRepository,
    ):
        self.rule_repository = rule_repository
        self.strategy_repository = strategy_repository

    @handle_app_errors
    def create(self, input_dto: CreateStrategyRuleInputDTO) -> StrategyRuleDTO:
        # 確認策略存在
        if not self.strategy_repository.find_by_id(input_dto.strategy_id):
            raise ValueError(f"Strategy {input_dto.strategy_id} not found")

        rule = StrategyRule.create(
            strategy_id=input_dto.strategy_id,
            side=RuleSide.from_str(input_dto.side),
            expression1=input_dto.expression1,
            operator=input_dto.operator,
            expression2=input_dto.expression2,
            price_source=input_dto.price_source,
            order_pct=input_dto.order_pct,
            sell_pct=input_dto.sell_pct,
            rule_id=None,
        )
        saved = self.rule_repository.save(rule)
        return StrategyRuleDTO(
            rule_id=saved.id,
            strategy_id=saved.strategy_id,
            side=saved.side.value,
            expression1=saved.expression1,
            operator=saved.operator,
            expression2=saved.expression2,
            price_source=saved.price_source,
            order_pct=saved.order_pct,
            sell_pct=saved.sell_pct,
        )

    @handle_app_errors
    def update(self, input_dto: UpdateStrategyRuleInputDTO) -> StrategyRuleDTO:
        if not self.strategy_repository.find_by_id(input_dto.strategy_id):
            raise ValueError(f"Strategy {input_dto.strategy_id} not found")

        rule = StrategyRule.create(
            strategy_id=input_dto.strategy_id,
            side=RuleSide.from_str(input_dto.side),
            expression1=input_dto.expression1,
            operator=input_dto.operator,
            expression2=input_dto.expression2,
            price_source=input_dto.price_source,
            order_pct=input_dto.order_pct,
            sell_pct=input_dto.sell_pct,
            rule_id=input_dto.rule_id,
        )
        saved = self.rule_repository.save(rule)
        return StrategyRuleDTO(
            rule_id=saved.id,
            strategy_id=saved.strategy_id,
            side=saved.side.value,
            expression1=saved.expression1,
            operator=saved.operator,
            expression2=saved.expression2,
            price_source=saved.price_source,
            order_pct=saved.order_pct,
            sell_pct=saved.sell_pct,
        )

    @handle_app_errors
    def list_by_strategy(self, strategy_id: int) -> ListStrategyRulesOutputDTO:
        rules = self.rule_repository.find_by_strategy(strategy_id)
        return ListStrategyRulesOutputDTO(
            rules=[
                StrategyRuleDTO(
                    rule_id=r.id,
                    strategy_id=r.strategy_id,
                    side=r.side.value,
                    expression1=r.expression1,
                    operator=r.operator,
                    expression2=r.expression2,
                    price_source=r.price_source,
                    order_pct=r.order_pct,
                    sell_pct=r.sell_pct,
                )
                for r in rules
            ]
        )

    @handle_app_errors
    def delete(self, input_dto: DeleteStrategyRuleInputDTO) -> DeleteStrategyRuleOutputDTO:
        ok = self.rule_repository.delete(input_dto.rule_id)
        return DeleteStrategyRuleOutputDTO(success=ok)

