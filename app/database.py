"""
Модуль базы данных.
Настраивает асинхронный движок SQLAlchemy и фабрику сессий для работы с PostgreSQL.
"""

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base

from app.config import DATABASE_URL

# Создаём асинхронный движок SQLAlchemy с URL из конфигурации.
# echo=False отключает логирование SQL-запросов в консоль (можно включить для отладки).
engine = create_async_engine(DATABASE_URL, echo=False)

# Создаём фабрику асинхронных сессий.
# expire_on_commit=False предотвращает автоматическое повторное чтение данных
# из БД после коммита, что повышает производительность.
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False
)

# Базовый класс для всех ORM-моделей через declarative_base().
# Используется для регистрации метаданных и создания таблиц.
Base = declarative_base()
