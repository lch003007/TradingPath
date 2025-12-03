"""
sql_position_snapshot_repository.py - PositionSnapshotRepository 實作
使用 SQLAlchemy 實作 PositionSnapshotRepository 介面
"""

from datetime import date
from typing import List
from sqlalchemy.exc import IntegrityError

from src.core.db.base import BaseRepository
from src.core.db.connection import get_session
from src.contexts.backtest.infra.schema.position_snapshots import PositionSnapshots as PositionSnapshotsSchema
from src.contexts.backtest.domain.entities.position_snapshot import PositionSnapshot as PositionSnapshotEntity
from src.contexts.backtest.domain.repositories.position_snapshot_repository import PositionSnapshotRepository
from src.core.logger.logger import logger


class SqlPositionSnapshotRepository(BaseRepository[PositionSnapshotsSchema], PositionSnapshotRepository):
    """
    PositionSnapshotRepository 實作
    
    繼承 BaseRepository 和實作 PositionSnapshotRepository 介面
    負責 PositionSnapshot 實體的資料存取
    統一使用 core/db 中的 session
    """
    
    def __init__(self):
        """初始化 PositionSnapshotRepository"""
        super().__init__(PositionSnapshotsSchema)
    
    def save(self, position_snapshot: PositionSnapshotEntity) -> PositionSnapshotEntity:
        """
        儲存持倉快照（新增或更新）
        
        Args:
            position_snapshot: 要儲存的持倉快照實體
            
        Returns:
            儲存後的持倉快照實體
        """
        with get_session() as session:
            try:
                snapshot_schema = session.query(PositionSnapshotsSchema).filter_by(
                    backtest_id=position_snapshot.backtest_id,
                    symbol=position_snapshot.symbol,
                    date=position_snapshot.date
                ).first()
                
                if snapshot_schema:
                    # 更新現有快照
                    self._update_schema_from_entity(snapshot_schema, position_snapshot)
                    session.flush()
                    logger.db_info(f"Update success table={self.table_name} backtest_id={position_snapshot.backtest_id} symbol={position_snapshot.symbol} date={position_snapshot.date}")
                else:
                    # 新增快照
                    snapshot_schema = self._entity_to_schema(position_snapshot)
                    session.add(snapshot_schema)
                    session.flush()
                    logger.db_info(f"Insert success table={self.table_name} backtest_id={position_snapshot.backtest_id} symbol={position_snapshot.symbol} date={position_snapshot.date}")
                
                return position_snapshot
                
            except IntegrityError as e:
                logger.db_error(f"Save failed table={self.table_name} backtest_id={position_snapshot.backtest_id} error={type(e).__name__}")
                raise
    
    def find_by_backtest_id_and_date(
        self,
        backtest_id: str,
        date: date
    ) -> List[PositionSnapshotEntity]:
        """
        根據回測任務 ID 和日期查詢持倉快照列表
        
        Args:
            backtest_id: 回測任務 ID
            date: 日期
            
        Returns:
            持倉快照實體列表
        """
        with get_session() as session:
            snapshot_schemas = session.query(PositionSnapshotsSchema).filter_by(
                backtest_id=backtest_id,
                date=date
            ).all()
            snapshots = [self._schema_to_entity(schema) for schema in snapshot_schemas]
            
            logger.db_info(f"Query by backtest_id={backtest_id} date={date} table={self.table_name} count={len(snapshots)}")
            return snapshots
    
    def find_by_backtest_id_and_symbol(
        self,
        backtest_id: str,
        symbol: str
    ) -> List[PositionSnapshotEntity]:
        """
        根據回測任務 ID 和股票代碼查詢持倉快照列表
        
        Args:
            backtest_id: 回測任務 ID
            symbol: 股票代碼
            
        Returns:
            持倉快照實體列表
        """
        with get_session() as session:
            snapshot_schemas = session.query(PositionSnapshotsSchema).filter_by(
                backtest_id=backtest_id,
                symbol=symbol
            ).order_by(PositionSnapshotsSchema.date).all()
            snapshots = [self._schema_to_entity(schema) for schema in snapshot_schemas]
            
            logger.db_info(f"Query by backtest_id={backtest_id} symbol={symbol} table={self.table_name} count={len(snapshots)}")
            return snapshots
    
    def find_by_backtest_id(self, backtest_id: str) -> List[PositionSnapshotEntity]:
        """
        根據回測任務 ID 查詢所有持倉快照
        
        Args:
            backtest_id: 回測任務 ID
            
        Returns:
            持倉快照實體列表
        """
        with get_session() as session:
            snapshot_schemas = session.query(PositionSnapshotsSchema).filter_by(
                backtest_id=backtest_id
            ).order_by(PositionSnapshotsSchema.date, PositionSnapshotsSchema.symbol).all()
            snapshots = [self._schema_to_entity(schema) for schema in snapshot_schemas]
            
            logger.db_info(f"Query by backtest_id={backtest_id} table={self.table_name} count={len(snapshots)}")
            return snapshots
    
    def delete_by_backtest_id(self, backtest_id: str) -> bool:
        """
        刪除指定回測任務的所有持倉快照
        
        Args:
            backtest_id: 回測任務 ID
            
        Returns:
            True 如果刪除成功，否則為 False
        """
        with get_session() as session:
            try:
                deleted_count = session.query(PositionSnapshotsSchema).filter_by(backtest_id=backtest_id).delete()
                session.flush()
                
                logger.db_info(f"Delete by backtest_id={backtest_id} table={self.table_name} count={deleted_count}")
                return deleted_count > 0
                
            except Exception as e:
                logger.db_error(f"Delete failed table={self.table_name} backtest_id={backtest_id} error={type(e).__name__}")
                raise
    
    def _entity_to_schema(self, position_snapshot: PositionSnapshotEntity) -> PositionSnapshotsSchema:
        """
        將 Domain 實體轉換為 ORM Schema
        
        Args:
            position_snapshot: Domain 實體
            
        Returns:
            ORM Schema
        """
        return PositionSnapshotsSchema(
            backtest_id=position_snapshot.backtest_id,
            symbol=position_snapshot.symbol,
            date=position_snapshot.date,
            quantity=position_snapshot.quantity,
            avg_price=position_snapshot.avg_price,
            value=position_snapshot.value
        )
    
    def _schema_to_entity(self, snapshot_schema: PositionSnapshotsSchema) -> PositionSnapshotEntity:
        """
        將 ORM Schema 轉換為 Domain 實體
        
        Args:
            snapshot_schema: ORM Schema
            
        Returns:
            Domain 實體
        """
        # 直接建立實體（不通過 create 方法，因為資料已經驗證過）
        return PositionSnapshotEntity(
            backtest_id=snapshot_schema.backtest_id,
            symbol=snapshot_schema.symbol,
            date=snapshot_schema.date,
            quantity=snapshot_schema.quantity,
            avg_price=snapshot_schema.avg_price,
            value=snapshot_schema.value
        )
    
    def _update_schema_from_entity(self, snapshot_schema: PositionSnapshotsSchema, position_snapshot: PositionSnapshotEntity) -> None:
        """
        更新 ORM Schema 的資料
        
        Args:
            snapshot_schema: ORM Schema
            position_snapshot: Domain 實體
        """
        snapshot_schema.quantity = position_snapshot.quantity
        snapshot_schema.avg_price = position_snapshot.avg_price
        snapshot_schema.value = position_snapshot.value

