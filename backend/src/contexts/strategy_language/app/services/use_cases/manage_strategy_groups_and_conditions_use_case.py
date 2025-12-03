"""
manage_strategy_groups_and_conditions_use_case.py - 管理策略群組與條件 Use Case
實作管理策略群組與條件的業務邏輯
"""

from typing import List
from src.contexts.strategy_language.app.dtos.manage_strategy_groups_and_conditions_dto import (
    ManageStrategyGroupsAndConditionsInputDTO,
    ManageStrategyGroupsAndConditionsOutputDTO,
)
from src.contexts.strategy_language.app.errors import StrategyGroupManagementError
from src.contexts.strategy_language.domain.repositories.strategy_group_repository import StrategyGroupRepository
from src.contexts.strategy_language.domain.repositories.condition_repository import ConditionRepository
from src.contexts.strategy_language.domain.entities.strategy_group import StrategyGroup
from src.contexts.strategy_language.domain.entities.strategy_condition import StrategyCondition
from src.contexts.strategy_language.domain.entities.value_objects.strategy_operator import StrategyOperator
from src.contexts.strategy_language.domain.entities.value_objects.strategy_operand import StrategyOperand, OperandType
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class ManageStrategyGroupsAndConditionsUseCase:
    """
    管理策略群組與條件 Use Case
    
    流程：
    1. 新增或更新策略群組
    2. 新增或更新策略條件
    3. 儲存全部資料
    4. 回傳更新後 group id
    
    錯誤：
    - StrategyGroupManagementError: 群組管理失敗
    """
    
    def __init__(
        self,
        strategy_group_repository: StrategyGroupRepository,
        condition_repository: ConditionRepository
    ):
        """
        初始化 ManageStrategyGroupsAndConditionsUseCase
        
        Args:
            strategy_group_repository: 策略群組儲存庫
            condition_repository: 條件儲存庫
        """
        self.strategy_group_repository = strategy_group_repository
        self.condition_repository = condition_repository
    
    def _dto_to_group_entity(self, input_dto: ManageStrategyGroupsAndConditionsInputDTO) -> StrategyGroup:
        """
        將 DTO 轉換為 StrategyGroup Entity
        
        Args:
            input_dto: 輸入 DTO
            
        Returns:
            StrategyGroup: 策略群組實體
        """
        if input_dto.group_id:
            # 更新現有群組
            existing_group = self.strategy_group_repository.find_by_id(input_dto.group_id)
            if existing_group:
                existing_group.update_name(input_dto.group_name)
                return existing_group
        
        # 建立新群組
        return StrategyGroup.create(
            name=input_dto.group_name,
            description=None,
            group_id=input_dto.group_id
        )
    
    def _dto_to_condition_entity(self, condition_dto, strategy_id: str) -> StrategyCondition:
        """
        將 DTO 轉換為 StrategyCondition Entity
        
        Args:
            condition_dto: 條件 DTO
            strategy_id: 策略 ID
            
        Returns:
            StrategyCondition: 策略條件實體
        """
        # 建立運算子
        operator = StrategyOperator(
            code=condition_dto.operator_code,
            symbol=self._get_operator_symbol(condition_dto.operator_code),
            description=self._get_operator_description(condition_dto.operator_code)
        )
        
        # 建立運算元
        left_operand = StrategyOperand(
            type=OperandType[condition_dto.left_type],
            value=condition_dto.left_value
        )
        
        right_operand = StrategyOperand(
            type=OperandType[condition_dto.right_type],
            value=condition_dto.right_value
        )
        
        # 建立或更新條件
        if condition_dto.id:
            existing_condition = self.condition_repository.find_by_id(condition_dto.id)
            if existing_condition:
                existing_condition.update_operator(operator)
                existing_condition.update_left_operand(left_operand)
                existing_condition.update_right_operand(right_operand)
                return existing_condition
        
        return StrategyCondition.create(
            strategy_id=strategy_id,
            operator=operator,
            left_operand=left_operand,
            right_operand=right_operand,
            logic_node_id=condition_dto.logic_node_id,
            condition_id=condition_dto.id
        )
    
    def _get_operator_symbol(self, code: str) -> str:
        """根據運算子代碼獲取符號"""
        symbol_map = {
            "GT": ">", "GTE": ">=", "LT": "<", "LTE": "<=",
            "EQ": "==", "NEQ": "!=",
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
    
    @handle_app_errors
    def execute(self, input_dto: ManageStrategyGroupsAndConditionsInputDTO) -> ManageStrategyGroupsAndConditionsOutputDTO:
        """
        執行管理策略群組與條件流程
        
        Args:
            input_dto: 管理策略群組與條件輸入 DTO
            
        Returns:
            ManageStrategyGroupsAndConditionsOutputDTO: 管理策略群組與條件輸出 DTO
            
        Raises:
            StrategyGroupManagementError: 群組管理失敗
        """
        logger.info(
            f"ManageStrategyGroupsAndConditionsUseCase.execute - "
            f"開始管理群組與條件 group_id={input_dto.group_id} group_name={input_dto.group_name} "
            f"conditions_count={len(input_dto.conditions)}"
        )
        
        try:
            # 1. 新增或更新策略群組
            group = self._dto_to_group_entity(input_dto)
            saved_group = self.strategy_group_repository.save(group)
            logger.info(
                f"ManageStrategyGroupsAndConditionsUseCase.execute - "
                f"已儲存群組 group_id={saved_group.id} group_name={saved_group.name}"
            )
            
            # 2. 新增或更新策略條件
            saved_conditions = []
            for condition_dto in input_dto.conditions:
                try:
                    condition = self._dto_to_condition_entity(
                        condition_dto=condition_dto,
                        strategy_id=condition_dto.strategy_id
                    )
                    saved_condition = self.condition_repository.save(condition)
                    saved_conditions.append(saved_condition)
                    logger.info(
                        f"ManageStrategyGroupsAndConditionsUseCase.execute - "
                        f"已儲存條件 condition_id={saved_condition.id}"
                    )
                except Exception as e:
                    logger.error(
                        f"ManageStrategyGroupsAndConditionsUseCase.execute - "
                        f"儲存條件失敗: {str(e)}"
                    )
                    raise StrategyGroupManagementError(f"儲存條件失敗: {str(e)}")
            
            logger.info(
                f"ManageStrategyGroupsAndConditionsUseCase.execute - "
                f"成功管理群組與條件 group_id={saved_group.id} conditions_count={len(saved_conditions)}"
            )
            
            return ManageStrategyGroupsAndConditionsOutputDTO(
                success=True,
                updated_group_id=saved_group.id
            )
            
        except StrategyGroupManagementError:
            raise
        except Exception as e:
            logger.error(f"ManageStrategyGroupsAndConditionsUseCase.execute - 未預期的錯誤: {str(e)}")
            raise StrategyGroupManagementError(f"管理群組與條件失敗: {str(e)}")


