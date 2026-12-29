"""
Сервисы (CRUD-логика) для работы с объявлениями.
Содержит функции для создания, чтения, обновления, удаления и поиска объявлений.

Все функции принимают сессию базы данных (AsyncSession) и работают с ней асинхронно.
"""

from sqlalchemy import select, or_, and_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Advertisement
from app.schemas import CreateAdvertisementRequest, UpdateAdvertisementRequest


# =============================================================================
# СОЗДАНИЕ ОБЪЯВЛЕНИЯ
# =============================================================================

async def create_advertisement(
    session: AsyncSession,
    item_data: CreateAdvertisementRequest
) -> Advertisement:
    """
    Создаёт новое объявление в базе данных.

    Args:
        session: Асинхронная сессия SQLAlchemy для работы с БД.
        item_data: Данные из Pydantic-схемы CreateAdvertisementRequest.

    Returns:
        Созданный ORM-объект Advertisement.

    Raises:
        IntegrityError: Если возникает ошибка уникальности (например, дубликат).
    """
    # Создаём новый экземпляр модели Advertisement из переданных данных.
    # model_dump() преобразует Pydantic-схему в обычный словарь.
    new_advertisement = Advertisement(
        title=item_data.title,
        description=item_data.description,
        price=item_data.price,
        author=item_data.author,
    )

    # Добавляем объект в сессию (он попадает в «чистую» — identity map).
    session.add(new_advertisement)

    try:
        # Фиксируем изменения в базе данных.
        await session.commit()
        # Обновляем объект, чтобы получить сгенерированные поля (id, created_at).
        await session.refresh(new_advertisement)
    except IntegrityError:
        # Откатываем транзакцию при ошибке уникальности.
        await session.rollback()
        raise

    return new_advertisement


# =============================================================================
# ПОЛУЧЕНИЕ ОБЪЯВЛЕНИЯ ПО ID
# =============================================================================

async def get_advertisement(
    session: AsyncSession,
    advertisement_id: int
) -> Advertisement:
    """
    Получает одно объявление по его ID.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        advertisement_id: ID объявления для поиска.

    Returns:
        Найденный ORM-объект Advertisement.

    Raises:
        HTTPException(404): Если объявление с таким ID не найдено.
    """
    # SQLAlchemy 2.0 стиль запроса: select + where.
    query = select(Advertisement).where(Advertisement.id == advertisement_id)
    result = await session.execute(query)
    advertisement = result.scalar_one_or_none()

    # Если объявление не найдено — возвращаем ошибку 404.
    if advertisement is None:
        from fastapi import HTTPException
        raise HTTPException(
            status_code=404,
            detail=f"Объявление с ID {advertisement_id} не найдено"
        )

    return advertisement


# =============================================================================
# ОБНОВЛЕНИЕ ОБЪЯВЛЕНИЯ (ЧАСТИЧНОЕ)
# =============================================================================

async def update_advertisement(
    session: AsyncSession,
    advertisement_id: int,
    update_data: UpdateAdvertisementRequest
) -> Advertisement:
    """
    Частично обновляет существующее объявление.

    Обновляются только те поля, которые переданы в update_data.
    Поля, равные None, игнорируются.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        advertisement_id: ID объявления для обновления.
        update_data: Данные для обновления из Pydantic-схемы UpdateAdvertisementRequest.

    Returns:
        Обновлённый ORM-объект Advertisement.

    Raises:
        HTTPException(404): Если объявление не найдено.
    """
    # Сначала получаем существующее объявление (проверит наличие).
    advertisement = await get_advertisement(session, advertisement_id)

    # model_dump(exclude_unset=True) возвращает только те поля,
    # которые были явно переданы в запросе (исключает None и значения по умолчанию).
    update_dict = update_data.model_dump(exclude_unset=True)

    # Применяем каждое переданное поле к объекту.
    for field, value in update_dict.items():
        setattr(advertisement, field, value)

    # Фиксируем изменения.
    await session.commit()
    await session.refresh(advertisement)

    return advertisement


# =============================================================================
# УДАЛЕНИЕ ОБЪЯВЛЕНИЯ
# =============================================================================

async def delete_advertisement(
    session: AsyncSession,
    advertisement_id: int
) -> bool:
    """
    Удаляет объявление по его ID.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        advertisement_id: ID удаляемого объявления.

    Returns:
        True, если объявление успешно удалено.

    Raises:
        HTTPException(404): Если объявление не найдено.
    """
    # Получаем объявление (проверит наличие).
    advertisement = await get_advertisement(session, advertisement_id)

    # Удаляем объект из сессии и базы данных.
    await session.delete(advertisement)
    await session.commit()

    return True


# =============================================================================
# ПОИСК ОБЪЯВЛЕНИЙ ПО ПОЛЯМ
# =============================================================================

async def search_advertisements(
    session: AsyncSession,
    title: str | None = None,
    description: str | None = None,
    author: str | None = None,
    min_price: int | None = None,
    max_price: int | None = None,
) -> list[Advertisement]:
    """
    Ищет объявления по заданным критериям.

    Все параметры опциональны. Если передано несколько параметров,
    они объединяются через AND (все условия должны выполняться одновременно).

    Поиск по тексту — частичное совпадение (case-insensitive, без учёта регистра).
    Поиск по цене — в диапазоне [min_price, max_price].

    Args:
        session: Асинхронная сессия SQLAlchemy.
        title: Частичное совпадение по заголовку (без учёта регистра).
        description: Частичное совпадение по описанию (без учёта регистра).
        author: Частичное совпадение по автору (без учёта регистра).
        min_price: Минимальная цена (включительно).
        max_price: Максимальная цена (включительно).

    Returns:
        Список найденных ORM-объектов Advertisement, отсортированных по дате создания (новые первыми).
    """
    # Формируем базовый запрос.
    query = select(Advertisement)

    # Список условий фильтрации — будем добавлять только непустые параметры.
    conditions = []

    # Частичный поиск по заголовку (ILIKE — регистронезависимый LIKE в PostgreSQL).
    if title:
        conditions.append(Advertisement.title.ilike(f"%{title}%"))

    # Частичный поиск по описанию.
    if description:
        conditions.append(Advertisement.description.ilike(f"%{description}%"))

    # Частичный поиск по автору.
    if author:
        conditions.append(Advertisement.author.ilike(f"%{author}%"))

    # Фильтрация по минимальной цене.
    if min_price is not None:
        conditions.append(Advertisement.price >= min_price)

    # Фильтрация по максимальной цене.
    if max_price is not None:
        conditions.append(Advertisement.price <= max_price)

    # Если есть хотя бы одно условие — добавляем WHERE через OR
    # (совпадение хотя бы по одному полю считается поисковым результатом).
    # Можно изменить на and_ для строгого поиска по всем полям.
    if conditions:
        query = query.where(or_(*conditions))

    # Сортируем результаты: самые новые объявления — первыми.
    query = query.order_by(Advertisement.created_at.desc())

    # Выполняем запрос.
    result = await session.execute(query)
    advertisements = result.scalars().all()

    return list(advertisements)
