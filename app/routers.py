"""
Роутеры (маршруты) для API объявлений.
Определяет все HTTP-эндпоинты для CRUD-операций с объявлениями.
"""

from fastapi import APIRouter, Depends, Query, HTTPException

from app.dependencies import SessionDep
from app import services
from app import schemas

# Создаём роутер с префиксом /advertisement.
# Все маршруты в этом роутере будут начинаться с /advertisement.
# tags используется для группировки в Swagger UI (документация).
router = APIRouter(
    prefix="/advertisement",
    tags=["Advertisement"]
)


# =============================================================================
# POST /advertisement — Создание нового объявления
# =============================================================================

@router.post(
    "/",
    response_model=schemas.CreateAdvertisementResponse,
    status_code=201,
    summary="Создать новое объявление",
    description="Создаёт новое объявление о покупке/продаже и возвращает его ID."
)
async def create_advertisement(
    item_data: schemas.CreateAdvertisementRequest,
    session: SessionDep
):
    """
    Создаёт новое объявление.

    Принимает данные в теле запроса (JSON) и сохраняет их в базе данных.
    Возвращает ID созданного объявления со статусом 201 (Created).

    Пример тела запроса:
    ```json
    {
        "title": "Продаю велосипед",
        "description": "Отличный велосипед, состояние нового",
        "price": 15000,
        "author": "Иван Иванов"
    }
    ```
    """
    try:
        advertisement = await services.create_advertisement(session, item_data)
    except Exception as e:
        # Обработка ошибок уникальности или других ограничений БД.
        raise HTTPException(status_code=400, detail=f"Ошибка при создании объявления: {str(e)}")

    return schemas.CreateAdvertisementResponse(id=advertisement.id)


# =============================================================================
# GET /advertisement/{advertisement_id} — Получение объявления по ID
# =============================================================================

@router.get(
    "/{advertisement_id}",
    response_model=schemas.GetAdvertisementResponse,
    summary="Получить объявление по ID",
    description="Возвращает полное объявление по его уникальному ID."
)
async def get_advertisement(
    advertisement_id: int,
    session: SessionDep
):
    """
    Получает одно объявление по его ID.

    Если объявление с таким ID не существует, возвращает ошибку 404.

    Пример ответа:
    ```json
    {
        "id": 1,
        "title": "Продаю велосипед",
        "description": "Отличный велосипед, состояние нового",
        "price": 15000,
        "author": "Иван Иванов",
        "created_at": "2025-01-15T10:30:00+03:00"
    }
    ```
    """
    try:
        advertisement = await services.get_advertisement(session, advertisement_id)
    except HTTPException:
        # HTTPException уже содержит нужную информацию — просто перекидываем дальше.
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка при получении объявления: {str(e)}")

    return schemas.GetAdvertisementResponse(
        id=advertisement.id,
        title=advertisement.title,
        description=advertisement.description,
        price=advertisement.price,
        author=advertisement.author,
        created_at=advertisement.created_at,
    )


# =============================================================================
# PATCH /advertisement/{advertisement_id} — Частичное обновление объявления
# =============================================================================

@router.patch(
    "/{advertisement_id}",
    response_model=schemas.UpdateAdvertisementResponse,
    summary="Частично обновить объявление",
    description="Обновляет только переданные поля объявления. Не переданные поля остаются без изменений."
)
async def update_advertisement(
    advertisement_id: int,
    update_data: schemas.UpdateAdvertisementRequest,
    session: SessionDep
):
    """
    Частично обновляет существующее объявление.

    Можно обновить любое подмножество полей (title, description, price, author).
    Поля, которые не переданы, останутся без изменений.

    Пример тела запроса (обновляем только заголовок и цену):
    ```json
    {
        "title": "Продаю велосипед горный",
        "price": 12000
    }
    ```
    """
    try:
        advertisement = await services.update_advertisement(session, advertisement_id, update_data)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка при обновлении объявления: {str(e)}")

    return schemas.UpdateAdvertisementResponse(
        id=advertisement.id,
        title=advertisement.title,
        description=advertisement.description,
        price=advertisement.price,
        author=advertisement.author,
        created_at=advertisement.created_at,
    )


# =============================================================================
# DELETE /advertisement/{advertisement_id} — Удаление объявления
# =============================================================================

@router.delete(
    "/{advertisement_id}",
    response_model=schemas.OKResponse,
    summary="Удалить объявление",
    description="Удаляет объявление по его ID. Если объявление не найдено — возвращает 404."
)
async def delete_advertisement(
    advertisement_id: int,
    session: SessionDep
):
    """
    Удаляет объявление по его ID.

    Возвращает {"status": "ok"} при успешном удалении.
    Если объявление не найдено — возвращает ошибку 404.
    """
    try:
        await services.delete_advertisement(session, advertisement_id)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка при удалении объявления: {str(e)}")

    return schemas.OKResponse(status="ok")


# =============================================================================
# GET /advertisement?{query_string} — Поиск объявлений по полям
# =============================================================================

@router.get(
    "/search",
    response_model=list[schemas.AdvertisementSearchResponse],
    summary="Поиск объявлений по полям",
    description=(
        "Ищет объявления по заданным критериям. "
        "Все параметры опциональны — можно искать по любому подмножеству полей. "
        "Поиск по тексту — частичное совпадение без учёта регистра. "
        "По цене — в заданном диапазоне."
    )
)
async def search_advertisements(
    session: SessionDep,
    title: str | None = Query(None, description="Частичное совпадение по заголовку"),
    description: str | None = Query(None, description="Частичное совпадение по описанию"),
    author: str | None = Query(None, description="Частичное совпадение по автору"),
    min_price: int | None = Query(None, ge=0, description="Минимальная цена"),
    max_price: int | None = Query(None, ge=0, description="Максимальная цена"),
):
    """
    Ищет объявления по заданным критериям.

    Параметры поиска (все опциональны):
        title       — частичное совпадение по заголовку
        description — частичное совпадение по описанию
        author      — частичное совпадение по автору
        min_price   — минимальная цена (включительно)
        max_price   — максимальная цена (включительно)

    Примеры запросов:
        GET /advertisement/search?title=велосипед
        GET /advertisement/search?author=Иван&min_price=1000
        GET /advertisement/search?max_price=5000

    Результаты сортируются по дате создания (новые объявления — первыми).
    """
    try:
        advertisements = await services.search_advertisements(
            session=session,
            title=title,
            description=description,
            author=author,
            min_price=min_price,
            max_price=max_price,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка при поиске объявлений: {str(e)}")

    # Преобразуем ORM-объекты в схемы ответа.
    return [
        schemas.AdvertisementSearchResponse(
            id=ad.id,
            title=ad.title,
            description=ad.description,
            price=ad.price,
            author=ad.author,
            created_at=ad.created_at,
        )
        for ad in advertisements
    ]
