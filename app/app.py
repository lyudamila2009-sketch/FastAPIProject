"""
Главный файл приложения FastAPI.
Создаёт экземпляр приложения, настраивает lifespan-хендлер и подключает роутеры.
"""

from fastapi import FastAPI

from app.lifespan import lifespan
from app.routers import router as advertisement_router

# Создаём экземпляр приложения FastAPI.
# - lifespan: хендлер для инициализации/очистки при старте/остановке
# - tags_metadata: используется для Swagger UI документации
app = FastAPI(
    title="Advertisement API",
    description="API для купли/продажи объявлений. Поддерживает CRUD-операции и поиск.",
    version="1.0.0",
    lifespan=lifespan,
)

# Подключаем роутер объявлений к приложению.
# Все маршруты из routers.py станут доступны по префиксу /advertisement.
app.include_router(advertisement_router)


# =============================================================================
# КОРНЕВОЙ ЭНДПОИНТ — проверка работоспособности
# =============================================================================

@app.get("/", tags=["Health"])
async def root():
    """
    Корневой эндпоинт для проверки работоспособности API.
    Возвращает приветственное сообщение.
    """
    return {
        "message": "Добро пожаловать в Advertisement API!",
        "docs": "/docs",
        "redoc": "/redoc",
    }
