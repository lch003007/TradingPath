"""
sql_equity_curve_repository.py - EquityCurveRepository 實作
使用 SQLAlchemy 實作 EquityCurveRepository 介面
"""

from typing import List
from sqlalchemy.exc import IntegrityError

from src.core.db.base import BaseRepository
from src.core.db.connection import get_session
from src.contexts.backtest.infra.schema.equity_curve import EquityCurve as EquityCurveSchema
from src.contexts.backtest.domain.entities.equity_curve_point import EquityCurvePoint as EquityCurvePointEntity
from src.contexts.backtest.domain.repositories.equity_curve_repository import EquityCurveRepository
from src.core.logger.logger import logger


class SqlEquityCurveRepository(BaseRepository[EquityCurveSchema], EquityCurveRepository):
    """
    EquityCurveRepository 實作
    
    繼承 BaseRepository 和實作 EquityCurveRepository 介面
    負責 EquityCurvePoint 實體的資料存取
    統一使用 core/db 中的 session
    """
    
    def __init__(self):
        """初始化 EquityCurveRepository"""
        super().__init__(EquityCurveSchema)
    
    def save(self, equity_curve_point: EquityCurvePointEntity) -> EquityCurvePointEntity:
        """
        儲存資金曲線點（新增或更新）
        
        Args:
            equity_curve_point: 要儲存的資金曲線點實體
            
        Returns:
            儲存後的資金曲線點實體
        """
        with get_session() as session:
            try:
                point_schema = session.query(EquityCurveSchema).filter_by(
                    backtest_id=equity_curve_point.backtest_id,
                    date=equity_curve_point.date
                ).first()
                
                if point_schema:
                    # 更新現有點
                    self._update_schema_from_entity(point_schema, equity_curve_point)
                    session.flush()
                    logger.db_info(f"Update success table={self.table_name} backtest_id={equity_curve_point.backtest_id} date={equity_curve_point.date}")
                else:
                    # 新增點
                    point_schema = self._entity_to_schema(equity_curve_point)
                    session.add(point_schema)
                    session.flush()
                    logger.db_info(f"Insert success table={self.table_name} backtest_id={equity_curve_point.backtest_id} date={equity_curve_point.date}")
                
                return equity_curve_point
                
            except IntegrityError as e:
                logger.db_error(f"Save failed table={self.table_name} backtest_id={equity_curve_point.backtest_id} error={type(e).__name__}")
                raise
    
    def find_by_backtest_id(self, backtest_id: int) -> List[EquityCurvePointEntity]:
        """
        根據回測任務 ID 查詢資金曲線點列表
        
        Args:
            backtest_id: 回測任務 ID
            
        Returns:
            資金曲線點實體列表（按日期排序）
        """
        with get_session() as session:
            point_schemas = session.query(EquityCurveSchema).filter_by(
                backtest_id=backtest_id
            ).order_by(EquityCurveSchema.date).all()
            points = [self._schema_to_entity(schema) for schema in point_schemas]
            
            logger.db_info(f"Query by backtest_id={backtest_id} table={self.table_name} count={len(points)}")
            return points
    
    def delete_by_backtest_id(self, backtest_id: int) -> bool:
        """
        刪除指定回測任務的所有資金曲線點
        
        Args:
            backtest_id: 回測任務 ID
            
        Returns:
            True 如果刪除成功，否則為 False
        """
        with get_session() as session:
            try:
                deleted_count = session.query(EquityCurveSchema).filter_by(backtest_id=backtest_id).delete()
                session.flush()
                
                logger.db_info(f"Delete by backtest_id={backtest_id} table={self.table_name} count={deleted_count}")
                return deleted_count > 0
                
            except Exception as e:
                logger.db_error(f"Delete failed table={self.table_name} backtest_id={backtest_id} error={type(e).__name__}")
                raise
    
    def _entity_to_schema(self, equity_curve_point: EquityCurvePointEntity) -> EquityCurveSchema:
        """
        將 Domain 實體轉換為 ORM Schema
        
        Args:
            equity_curve_point: Domain 實體
            
        Returns:
            ORM Schema
        """
        return EquityCurveSchema(
            backtest_id=equity_curve_point.backtest_id,
            date=equity_curve_point.date,
            equity=equity_curve_point.equity,
            drawdown=equity_curve_point.drawdown
        )
    
    def _schema_to_entity(self, point_schema: EquityCurveSchema) -> EquityCurvePointEntity:
        """
        將 ORM Schema 轉換為 Domain 實體
        
        Args:
            point_schema: ORM Schema
            
        Returns:
            Domain 實體
        """
        # 直接建立實體（不通過 create 方法，因為資料已經驗證過）
        return EquityCurvePointEntity(
            backtest_id=point_schema.backtest_id,
            date=point_schema.date,
            equity=point_schema.equity,
            drawdown=point_schema.drawdown
        )
    
    def _update_schema_from_entity(self, point_schema: EquityCurveSchema, equity_curve_point: EquityCurvePointEntity) -> None:
        """
        更新 ORM Schema 的資料
        
        Args:
            point_schema: ORM Schema
            equity_curve_point: Domain 實體
        """
        point_schema.equity = equity_curve_point.equity
        point_schema.drawdown = equity_curve_point.drawdown

