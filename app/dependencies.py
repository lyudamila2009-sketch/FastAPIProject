"""
Зависимости FastAPI.
Содержит dependency-функции, которые внедряются в маршруты для получения сессии БД.
"""

from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import Depends

from app.database import AsyncSessionLocal


async def get_db_session():
    """
    Dependency-функция для получения асинхронной сессии базы данных.
    
    FastAPI вызывает эту функцию перед выполнением маршрута,
    передавая готовую сессию через Depends(get_db_session).
    Контекстный менеджер гарантирует корректное закрытие сессии после завершения запроса.
    """
    async with AsyncSessionLocal() as session:
        yield session


# Создаём типизированную зависимость, которую удобно использовать в аннотациях маршрутов.
# SessionDep — это Annotated-тип, указывающий, что аргумент функции — это AsyncSession,
# полученный через Depends(get_db_session).
from typing import Annotated
SessionDep = Annotated[AsyncSession, Depends(get_db_session)]
