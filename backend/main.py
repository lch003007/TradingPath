"""
main.py - FastAPI 應用程式主入口
整合所有 API 路由和中介軟體
"""

import os
import sys
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

# 添加專案根目錄到 Python 路徑
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 載入配置
from src.core.config import settings

# 導入所有 schema 以確保外鍵引用正確解析
from src.contexts.user.infra.schema.user import User

# 建立 FastAPI 應用程式
app = FastAPI(
    title=settings.api.title,
    description=settings.api.description,
    version=settings.api.version_info,
    docs_url=settings.api.docs_url,
    redoc_url=settings.api.redoc_url,
    openapi_tags=[
        {
            "name": "使用者管理",
            "description": "使用者相關的 API 操作，包括註冊、登入、查詢等"
        }
    ]
)

# 添加 JWT 認證配置到 OpenAPI
def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    
    from fastapi.openapi.utils import get_openapi
    openapi_schema = get_openapi(
        title=app.title,
        version=app.version,
        description=app.description,
        routes=app.routes,
    )
    
    # 添加 JWT 認證配置
    openapi_schema["components"]["securitySchemes"] = {
        "BearerAuth": {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT",
            "description": "請輸入 JWT token，Swagger UI 會自動添加 'Bearer ' 前綴"
        }
    }
    
    # 添加全局安全配置
    openapi_schema["security"] = [{"BearerAuth": []}]
    
    # 添加標籤配置
    openapi_schema["tags"] = [
        {
            "name": "使用者管理",
            "description": "使用者相關的 API 操作，包括註冊、登入、查詢等"
        }
    ]
    
    # 為需要認證的端點添加安全要求
    protected_paths = [
        "/users/me",
        "/users/{user_id}",
        "/users/{user_id}/password", 
        "/users/{user_id}/email"
    ]
    
    for path in openapi_schema["paths"]:
        for method in openapi_schema["paths"][path]:
            # 檢查是否為需要認證的端點
            if any(protected_path in path for protected_path in protected_paths):
                openapi_schema["paths"][path][method]["security"] = [{"BearerAuth": []}]
    
    app.openapi_schema = openapi_schema
    return app.openapi_schema

app.openapi = custom_openapi

# 設定 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.security.cors_origins,
    allow_credentials=True,
    allow_methods=settings.security.cors_methods,
    allow_headers=settings.security.cors_headers,
)

# 添加認證中介軟體
from src.core.middleware.auth import AuthMiddleware
app.add_middleware(AuthMiddleware)

# 全域異常處理器
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """全域異常處理器"""
    return JSONResponse(
        status_code=500,
        content={
            "data": None,
            "error": {
                "code": "InternalServerError",
                "message": "Internal server error"
            }
        }
    )

# 健康檢查端點
@app.get(
    "/health",
    summary="健康檢查",
    description="檢查 API 服務是否正常運行",
    response_description="返回 API 服務狀態",
    responses={
        200: {
            "description": "服務正常",
            "content": {
                "application/json": {
                    "example": {
                        "data": {
                            "status": "healthy",
                            "message": "Base API is running"
                        },
                        "error": None
                    }
                }
            }
        }
    }
)
async def health_check():
    """
    健康檢查端點
    
    用於檢查 API 服務是否正常運行，通常用於負載均衡器或監控系統。
    
    返回服務狀態和運行訊息。
    """
    return {
        "data": {
            "status": "healthy",
            "message": "Base API is running"
        },
        "error": None
    }

# 包含 User API 路由
from src.contexts.user.api.routes import router as user_router
app.include_router(user_router)

# 包含 Alert API 路由
from src.contexts.alert.api.routes import router as alert_router
app.include_router(alert_router)

# 包含 Backtest API 路由
from src.contexts.backtest.api.routes import router as backtest_router
app.include_router(backtest_router)

# 包含 Market Data API 路由
from src.contexts.market_data.api.routes import router as market_data_router
app.include_router(market_data_router)

# 包含 Stock Pool API 路由
from src.contexts.stock_pool.api.routes import router as stock_pool_router
app.include_router(stock_pool_router)

# 包含 Screening API 路由
from src.contexts.screening.api.routes import router as screening_router
app.include_router(screening_router)

# 包含 Indicator Engine API 路由
from src.contexts.indicator_engine.api.routes import router as indicator_engine_router
app.include_router(indicator_engine_router)

# 包含 Strategy Language API 路由
from src.contexts.strategy_language.api.routes import router as strategy_language_router
app.include_router(strategy_language_router)

# 包含 User Portfolio API 路由
from src.contexts.user_portfolio.api.routes import router as user_portfolio_router
app.include_router(user_portfolio_router)

# 根路徑
@app.get(
    "/",
    summary="API 根路徑",
    description="返回 API 基本資訊和文檔連結",
    response_description="返回 API 歡迎訊息和相關連結",
    responses={
        200: {
            "description": "成功返回 API 資訊",
            "content": {
                "application/json": {
                    "example": {
                        "data": {
                            "message": "Welcome to Base API",
                            "version": "1.0.0",
                            "docs": "/docs"
                        },
                        "error": None
                    }
                }
            }
        }
    }
)
async def root():
    """
    API 根路徑
    
    返回 API 的基本資訊，包括版本號和文檔連結。
    
    提供 Swagger UI 文檔的連結。
    """
    return {
        "data": {
            "message": "Welcome to Base API",
            "version": "1.0.0",
            "docs": "/docs"
        },
        "error": None
    }

# 全局變數用於存儲 Job 實例
_daily_alert_monitor_job = None
_daily_market_data_sync_job = None


@app.on_event("startup")
async def startup_event():
    """應用程式啟動時執行"""
    global _daily_market_data_sync_job
    
    # 初始化並啟動每日市場資料同步 Job
    try:
        from src.contexts.market_data.app.jobs import DailyMarketDataSyncJob
        from src.contexts.market_data.app.services.use_cases.initialize_stock_list_use_case import InitializeStockListUseCase
        from src.contexts.market_data.app.services.use_cases.sync_daily_klines_use_case import SyncDailyKlinesUseCase
        from src.contexts.market_data.infra.repositories.stock_repository_impl import SqlStockRepository
        from src.contexts.market_data.infra.repositories.kline_repository_impl import SqlKlineRepository
        from src.contexts.market_data.infra.repositories.stock_update_history_repository_impl import SqlStockUpdateHistoryRepository
        from src.contexts.market_data.infra.repositories.tiingo_market_data_source import TiingoMarketDataSource
        from src.contexts.alert.app.jobs.daily_alert_monitor_job import DailyAlertMonitorJob
        
        # 手動創建依賴實例（因為這裡不在 FastAPI 的依賴注入上下文中）
        market_data_source = TiingoMarketDataSource()
        stock_repository = SqlStockRepository()
        kline_repository = SqlKlineRepository()
        stock_update_history_repository = SqlStockUpdateHistoryRepository()
        
        initialize_stock_list_use_case = InitializeStockListUseCase(
            market_data_source=market_data_source,
            stock_repository=stock_repository
        )
        sync_daily_klines_use_case = SyncDailyKlinesUseCase(
            stock_repository=stock_repository,
            kline_repository=kline_repository,
            stock_update_history_repository=stock_update_history_repository,
            market_data_source=market_data_source
        )
        
        _daily_market_data_sync_job = DailyMarketDataSyncJob(
            initialize_stock_list_use_case=initialize_stock_list_use_case,
            sync_daily_klines_use_case=sync_daily_klines_use_case
        )
        _daily_market_data_sync_job.start()
        
        from src.core.logger.logger import logger
        logger.info("✅ 每日市場資料同步 Job 已啟動")

        # 每日提醒監控 Job（17:00），開機若已過17:00立刻執行一次
        global _daily_alert_monitor_job
        _daily_alert_monitor_job = DailyAlertMonitorJob()
        _daily_alert_monitor_job.start()
        logger.info("✅ 每日提醒監控 Job 已啟動")
    except Exception as e:
        from src.core.logger.logger import logger
        logger.error(f"❌ 啟動每日市場資料同步 Job 失敗: {str(e)}")


@app.on_event("shutdown")
async def shutdown_event():
    """
    應用程式關閉時執行
    
    注意：
    - 停止所有後台任務（如 DailyMarketDataSyncJob）
    - 關閉資料庫連接（DatabaseConnection.close() 會由 uvicorn 自動處理）
    - asyncio.to_thread() 使用的線程池會由事件循環自動清理，無需手動關閉
    """
    global _daily_market_data_sync_job, _daily_alert_monitor_job
    
    if _daily_market_data_sync_job:
        _daily_market_data_sync_job.stop()
        from src.core.logger.logger import logger
        logger.info("✅ 每日市場資料同步 Job 已停止")

    if _daily_alert_monitor_job:
        _daily_alert_monitor_job.stop()
        from src.core.logger.logger import logger
        logger.info("✅ 每日提醒監控 Job 已停止")
    
    # 註：asyncio.to_thread() 使用的線程池由事件循環自動管理
    # 當事件循環關閉時（uvicorn shutdown），線程池會自動清理，無需手動關閉


if __name__ == "__main__":
    import uvicorn
    
    # 初始化資料庫
    try:
        from src.core.db.init_db import init_db
        print("正在初始化資料庫...")
        init_db()
        print("✅ 資料庫初始化完成")
    except Exception as e:
        print(f"❌ 資料庫初始化失敗: {e}")
        print("請確保 PostgreSQL 服務正在運行，並且資料庫設定正確")
    
    # 啟動伺服器
    print("\n🚀 啟動 Base API 伺服器...")
    print(f"📖 API 文件: {settings.api.full_docs_url}")
    print(f"🔍 ReDoc: http://{settings.api.host}:{settings.api.port}{settings.api.redoc_url}")
    print(f"❤️  健康檢查: http://{settings.api.host}:{settings.api.port}{settings.api.health_check_url}")
    
    uvicorn.run(
        "main:app",
        host=settings.api.host,
        port=settings.api.port,
        reload=True,
        log_level=settings.log_level.lower()
    )