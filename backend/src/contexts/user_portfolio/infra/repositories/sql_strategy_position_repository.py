"""
sql_strategy_position_repository.py - StrategyPosition Repository 實作
使用 SQLAlchemy 實作 StrategyPositionRepository 介面
"""

from typing import Optional, List
from sqlalchemy.exc import IntegrityError

from src.core.db.base import BaseRepository
from src.core.db.connection import get_session
from src.contexts.user_portfolio.infra.schema.strategy_positions import StrategyPositions as StrategyPositionsSchema
from src.contexts.user_portfolio.domain.entities.strategy_position import StrategyPosition as StrategyPositionEntity
from src.contexts.user_portfolio.domain.repositories.strategy_position_repository import StrategyPositionRepository
from src.core.logger.logger import logger


class SqlStrategyPositionRepository(BaseRepository[StrategyPositionsSchema], StrategyPositionRepository):
    """
    StrategyPosition Repository 實作
    
    繼承 BaseRepository 和實作 StrategyPositionRepository 介面
    負責 StrategyPosition 實體的資料存取
    統一使用 core/db 中的 session
    """
    
    def __init__(self):
        """初始化 StrategyPosition Repository"""
        super().__init__(StrategyPositionsSchema)
    
    def find_by_id(self, position_id: int) -> Optional[StrategyPositionEntity]:
        """
        根據持倉 ID 查詢策略持倉
        
        Args:
            position_id: 持倉 ID（整數）
            
        Returns:
            策略持倉實體，如果不存在則返回 None
        """
        with get_session() as session:
            position_schema = session.query(StrategyPositionsSchema).filter_by(position_id=position_id).first()
            
            if position_schema:
                logger.db_info(f"Fetch by position_id={position_id} table={self.table_name} result=found")
                return self._schema_to_entity(position_schema)
            else:
                logger.db_info(f"Fetch by position_id={position_id} table={self.table_name} result=not_found")
                return None
    
    def find_by_strategy_and_symbol(
        self,
        strategy_id: int,
        symbol: str
    ) -> Optional[StrategyPositionEntity]:
        """
        根據策略 ID 和股票代碼查詢策略持倉
        
        Args:
            strategy_id: 策略 ID（整數）
            symbol: 股票代碼
            
        Returns:
            策略持倉實體，如果不存在則返回 None
        """
        with get_session() as session:
            position_schema = session.query(StrategyPositionsSchema).filter_by(
                strategy_id=strategy_id,
                symbol=symbol.upper()
            ).first()
            
            if position_schema:
                logger.db_info(f"Fetch by strategy_id={strategy_id} symbol={symbol} table={self.table_name} result=found")
                return self._schema_to_entity(position_schema)
            else:
                logger.db_info(f"Fetch by strategy_id={strategy_id} symbol={symbol} table={self.table_name} result=not_found")
                return None
    
    def find_by_strategy_id(self, strategy_id: int) -> List[StrategyPositionEntity]:
        """
        根據策略 ID 查詢所有持倉
        
        Args:
            strategy_id: 策略 ID（整數）
            
        Returns:
            策略持倉實體列表
        """
        with get_session() as session:
            position_schemas = session.query(StrategyPositionsSchema).filter_by(strategy_id=strategy_id).all()
            positions = [self._schema_to_entity(schema) for schema in position_schemas]
            
            logger.db_info(f"Query by strategy_id={strategy_id} table={self.table_name} count={len(positions)}")
            return positions
    
    def find_by_user_id(self, user_id: int) -> List[StrategyPositionEntity]:
        """
        根據使用者 ID 查詢所有持倉
        
        Args:
            user_id: 使用者 ID（整數）
            
        Returns:
            策略持倉實體列表
        """
        with get_session() as session:
            position_schemas = session.query(StrategyPositionsSchema).filter_by(user_id=user_id).all()
            positions = [self._schema_to_entity(schema) for schema in position_schemas]
            
            logger.db_info(f"Query by user_id={user_id} table={self.table_name} count={len(positions)}")
            return positions
    
    def find_by_user_and_strategy(
        self,
        user_id: int,
        strategy_id: int
    ) -> List[StrategyPositionEntity]:
        """
        根據使用者 ID 和策略 ID 查詢所有持倉
        
        Args:
            user_id: 使用者 ID（整數）
            strategy_id: 策略 ID（整數）
            
        Returns:
            策略持倉實體列表
        """
        with get_session() as session:
            position_schemas = session.query(StrategyPositionsSchema).filter_by(
                user_id=user_id,
                strategy_id=strategy_id
            ).all()
            positions = [self._schema_to_entity(schema) for schema in position_schemas]
            
            logger.db_info(f"Query by user_id={user_id} strategy_id={strategy_id} table={self.table_name} count={len(positions)}")
            return positions
    
    def find_all(self) -> List[StrategyPositionEntity]:
        """
        查詢所有策略持倉
        
        Returns:
            所有策略持倉實體列表
        """
        with get_session() as session:
            position_schemas = session.query(StrategyPositionsSchema).all()
            positions = [self._schema_to_entity(schema) for schema in position_schemas]
            
            logger.db_info(f"Query all table={self.table_name} count={len(positions)}")
            return positions
    
    def save(self, position: StrategyPositionEntity) -> StrategyPositionEntity:
        """
        儲存策略持倉（新增或更新）
        
        Args:
            position: 要儲存的策略持倉實體
            
        Returns:
            儲存後的策略持倉實體（包含自動生成的 position_id）
        """
        with get_session() as session:
            try:
                # 如果 position_id 為 0 或 None，表示新實體，需要插入
                if position.position_id == 0 or position.position_id is None:
                    position_schema = self._entity_to_schema(position)
                    # 設置 position_id 為 None，讓資料庫自動生成
                    position_schema.position_id = None
                    session.add(position_schema)
                    session.flush()
                    # 更新實體的 position_id 為資料庫生成的值
                    position.position_id = position_schema.position_id
                    logger.db_info(f"Insert success table={self.table_name} position_id={position.position_id}")
                else:
                    # 嘗試查詢現有持倉
                    position_schema = session.query(StrategyPositionsSchema).filter_by(position_id=position.position_id).first()
                    
                    if position_schema:
                        # 更新現有持倉
                        self._update_schema_from_entity(position_schema, position)
                        session.flush()
                        logger.db_info(f"Update success table={self.table_name} position_id={position.position_id}")
                    else:
                        # 如果不存在但 position_id 不為 0，則插入（可能是在其他 session 中創建的）
                        position_schema = self._entity_to_schema(position)
                        session.add(position_schema)
                        session.flush()
                        logger.db_info(f"Insert success table={self.table_name} position_id={position.position_id}")
                
                return position
                
            except IntegrityError as e:
                logger.db_error(f"Save failed table={self.table_name} position_id={position.position_id} error={type(e).__name__}")
                raise
    
    def delete(self, position_id: int) -> bool:
        """
        刪除策略持倉
        
        Args:
            position_id: 持倉 ID（整數）
            
        Returns:
            是否成功刪除
        """
        with get_session() as session:
            try:
                position_schema = session.query(StrategyPositionsSchema).filter_by(position_id=position_id).first()
                
                if position_schema:
                    session.delete(position_schema)
                    session.flush()
                    logger.db_info(f"Delete success table={self.table_name} position_id={position_id}")
                    return True
                else:
                    logger.db_info(f"Delete failed table={self.table_name} position_id={position_id} result=not_found")
                    return False
                    
            except Exception as e:
                logger.db_error(f"Delete failed table={self.table_name} position_id={position_id} error={type(e).__name__}")
                raise
    
    def _entity_to_schema(self, position: StrategyPositionEntity) -> StrategyPositionsSchema:
        """
        將 Domain 實體轉換為 ORM Schema
        
        Args:
            position: Domain 實體
            
        Returns:
            ORM Schema
        """
        return StrategyPositionsSchema(
            position_id=position.position_id,
            strategy_id=position.strategy_id,
            user_id=position.user_id,
            symbol=position.symbol,
            quantity=position.quantity,
            avg_price=position.avg_price,
            updated_at=position.updated_at
        )
    
    def _schema_to_entity(self, position_schema: StrategyPositionsSchema) -> StrategyPositionEntity:
        """
        將 ORM Schema 轉換為 Domain 實體
        
        Args:
            position_schema: ORM Schema
            
        Returns:
            Domain 實體
        """
        # 直接建立實體，因為資料已經從資料庫取得，不需要再次驗證
        position = StrategyPositionEntity(
            position_id=position_schema.position_id,
            strategy_id=position_schema.strategy_id,
            user_id=position_schema.user_id,
            symbol=position_schema.symbol,
            quantity=position_schema.quantity,
            avg_price=position_schema.avg_price,
            updated_at=position_schema.updated_at
        )
        
        return position
    
    def _update_schema_from_entity(self, position_schema: StrategyPositionsSchema, position: StrategyPositionEntity) -> None:
        """
        更新 ORM Schema 的資料
        
        Args:
            position_schema: ORM Schema
            position: Domain 實體
        """
        position_schema.strategy_id = position.strategy_id
        position_schema.user_id = position.user_id
        position_schema.symbol = position.symbol
        position_schema.quantity = position.quantity
        position_schema.avg_price = position.avg_price
        position_schema.updated_at = position.updated_at


