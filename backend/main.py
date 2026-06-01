"""
Главный модуль FastAPI-приложения для демонстрации CI/CD пайплайна.

Функциональность:
- Healthcheck с проверкой подключения к MongoDB
- Эндпоинт версии приложения
- Структурированное JSON-логирование
- Корректная обработка жизненного цикла (startup/shutdown)
"""

import os
import logging
from datetime import datetime, timezone
from typing import Optional

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from pydantic import BaseModel, Field


# ============================================================
# Конфигурация логирования
# ============================================================
# Используем структурированный JSON-формат для удобного парсинга
# в системах мониторинга (Render.com, ELK, Grafana Loki)
logging.basicConfig(
    level=logging.INFO,
    format='{"timestamp": "%(asctime)s", "level": "%(levelname)s", "logger": "%(name)s", "message": "%(message)s"}',
    datefmt="%Y-%m-%dT%H:%M:%S",
)
logger = logging.getLogger("fastapi-app")


# ============================================================
# Конфигурация приложения (из переменных окружения)
# ============================================================
APP_TITLE: str = os.getenv("APP_TITLE", "CI/CD Pipeline Demo API")
APP_VERSION: str = os.getenv("APP_VERSION", "0.1.0-dev")
APP_DESCRIPTION: str = os.getenv(
    "APP_DESCRIPTION",
    "API для демонстрации непрерывной интеграции и доставки (CI/CD)",
)
ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")
MONGO_URL: str = os.getenv("MONGO_URL", "mongodb://admin:changeme@mongo:27017")
DB_NAME: str = os.getenv("DB_NAME", "mlops_db")

# Настройки CORS
ALLOWED_ORIGINS: list[str] = os.getenv("ALLOWED_ORIGINS", "*").split(",")


# ============================================================
# Инициализация FastAPI
# ============================================================
app = FastAPI(
    title=APP_TITLE,
    version=APP_VERSION,
    description=APP_DESCRIPTION,
    docs_url="/api/docs",          # Swagger UI
    redoc_url="/api/redoc",         # ReDoc
    openapi_url="/api/openapi.json", # OpenAPI схема
)

# Настройка CORS для локальной разработки
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)


# ============================================================
# Глобальные переменные для подключения к БД
# ============================================================
# Используем глобальные переменные уровня модуля
# В production рекомендуется использовать Dependency Injection
client: Optional[AsyncIOMotorClient] = None
db: Optional[AsyncIOMotorDatabase] = None


# ============================================================
# События жизненного цикла приложения
# ============================================================

@app.on_event("startup")
async def startup_event():
    """
    Выполняется при старте приложения.
    Устанавливает подключение к MongoDB и проверяет его работоспособность.
    """
    global client, db
    logger.info("Запуск приложения...")
    logger.info(f"Окружение: {ENVIRONMENT}")
    logger.info(f"Версия: {APP_VERSION}")
    logger.info(f"Подключение к MongoDB: {MONGO_URL}")

    try:
        # Создаём клиент MongoDB с таймаутом подключения
        client = AsyncIOMotorClient(
            MONGO_URL,
            serverSelectionTimeoutMS=5000,  # 5 секунд на подключение
            connectTimeoutMS=5000,
        )

        # Проверяем соединение (вызывает исключение при неудаче)
        await client.admin.command("ping")
        logger.info("✅ Успешное подключение к MongoDB")

        # Инициализируем базу данных
        db = client[DB_NAME]

        # Создаём индексы для коллекций (если нужно)
        await db.healthchecks.create_index("timestamp", expireAfterSeconds=86400)
        logger.info("✅ Индексы созданы")

    except Exception as e:
        logger.error(f"❌ Ошибка подключения к MongoDB: {e}")
        # Не завершаем приложение — позволим работать без БД
        # В production здесь должен быть exit(1) или перезапуск
        client = None
        db = None


@app.on_event("shutdown")
async def shutdown_event():
    """
    Выполняется при остановке приложения.
    Корректно закрывает соединение с MongoDB.
    """
    global client
    logger.info("Остановка приложения...")

    if client is not None:
        client.close()
        logger.info("✅ Соединение с MongoDB закрыто")

    logger.info("Приложение остановлено")


# ============================================================
# Pydantic модели (схемы данных)
# ============================================================

class HealthResponse(BaseModel):
    """
    Модель ответа для эндпоинта проверки здоровья.
    """
    status: str = Field(..., description="Общий статус сервиса")
    version: str = Field(..., description="Версия приложения")
    environment: str = Field(..., description="Окружение (development/production)")
    database: str = Field(..., description="Статус подключения к БД")
    timestamp: str = Field(..., description="Время проверки в ISO 8601")

    class Config:
        json_schema_extra = {
            "example": {
                "status": "healthy",
                "version": "0.1.0",
                "environment": "development",
                "database": "connected",
                "timestamp": "2025-01-15T10:30:00Z",
            }
        }


class ErrorResponse(BaseModel):
    """
    Модель ответа при ошибке.
    """
    error: str = Field(..., description="Тип ошибки")
    detail: str = Field(..., description="Подробное описание")
    timestamp: str = Field(..., description="Время возникновения ошибки")


class VersionResponse(BaseModel):
    """
    Модель ответа с информацией о версии приложения.
    """
    app: str = Field(..., description="Название приложения")
    version: str = Field(..., description="Семантическая версия")
    environment: str = Field(..., description="Текущее окружение")
    python_version: str = Field(..., description="Версия Python")


# ============================================================
# Middleware для логирования запросов
# ============================================================

@app.middleware("http")
async def log_requests(request, call_next):
    """
    Логирует все HTTP-запросы с временем выполнения.
    """
    start_time = datetime.now(timezone.utc)

    # Выполняем запрос
    response = await call_next(request)

    # Вычисляем время выполнения
    duration = (datetime.now(timezone.utc) - start_time).total_seconds() * 1000

    # Логируем
    logger.info(
        f"HTTP {request.method} {request.url.path} "
        f"→ {response.status_code} ({duration:.2f}ms)"
    )

    return response


# ============================================================
# Эндпоинты API
# ============================================================

@app.get(
    "/api/health",
    response_model=HealthResponse,
    summary="Проверка здоровья сервиса",
    description="""
    Проверяет состояние сервиса и всех его зависимостей:
    - Доступность самого API
    - Подключение к MongoDB
    
    Используется для:
    - Docker healthcheck
    - Мониторинга Render.com
    - CI/CD smoke-тестов
    """,
    responses={
        200: {"description": "Сервис работает нормально"},
        503: {"description": "Сервис недоступен"},
    },
)
async def health_check():
    """
    Healthcheck эндпоинт.
    
    Возвращает 200 если сервис и БД работают.
    Возвращает 503 если есть проблемы с БД.
    """
    # Проверяем подключение к БД
    db_status = "disconnected"

    if db is not None and client is not None:
        try:
            await client.admin.command("ping")
            db_status = "connected"
        except Exception as e:
            logger.error(f"Healthcheck: ошибка ping MongoDB: {e}")
            db_status = "disconnected"

    # Формируем ответ
    health_data = HealthResponse(
        status="healthy" if db_status == "connected" else "degraded",
        version=APP_VERSION,
        environment=ENVIRONMENT,
        database=db_status,
        timestamp=datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
    )

    # Если БД недоступна — возвращаем 503
    if db_status == "disconnected":
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=health_data.model_dump(),
        )

    return health_data


@app.get(
    "/api/version",
    response_model=VersionResponse,
    summary="Информация о версии",
    description="Возвращает информацию о версии приложения и окружении.",
)
async def get_version():
    """
    Эндпоинт для получения версии приложения.
    Полезен для:
    - Проверки успешности деплоя
    - Отладки окружений
    - Демонстрации смены версий в CI/CD
    """
    import sys

    return VersionResponse(
        app=APP_TITLE,
        version=APP_VERSION,
        environment=ENVIRONMENT,
        python_version=f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}",
    )


@app.get(
    "/api/",
    summary="Корневой эндпоинт API",
    description="Возвращает приветственное сообщение и ссылки на документацию.",
)
async def root():
    """
    Корневой эндпоинт — точка входа в API.
    """
    return {
        "message": f"Добро пожаловать в {APP_TITLE}",
        "version": APP_VERSION,
        "documentation": {
            "swagger": "/api/docs",
            "redoc": "/api/redoc",
        },
        "endpoints": {
            "health": "/api/health",
            "version": "/api/version",
        },
    }


# ============================================================
# Точка входа для прямого запуска (python main.py)
# ============================================================
if __name__ == "__main__":
    import uvicorn

    logger.info("Запуск через __main__")
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=(ENVIRONMENT == "development"),  # Автоперезагрузка только в dev
        log_level="info",
    )