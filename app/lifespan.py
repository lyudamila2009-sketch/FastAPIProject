"""
Lifespan-хендлер для FastAPI.
Управляет жизненным циклом приложения: создаёт таблицы при старте и закрывает движок при остановке.
"""

from contextlib import asynccontextmanager

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import sessionmaker

from app.database import engine, Base


@asynccontextmanager
async def lifespan(app):
    """
    Контекстный менеджер жизненного цикла приложения.
    
    При старте приложения создаёт все ORM-таблицы в базе данных.
    При остановке — корректно закрывает соединение с БД.
    """
    # === СТАРТ ===
    # Создаём все таблицы, определённые в Base.metadata, если они ещё не существуют.
    # run_sync выполняет синхронную операцию в пуле потоков async-движка.
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("✅ Все таблицы базы данных успешно созданы.")

    yield  # <-- Здесь приложение работает и обрабатывает запросы

    # === ОСТАНОВКА ===
    # Закрываем движок и все соединения с БД.
    await engine.dispose()
    print("🔌 Соединение с базой данных закрыто.")
