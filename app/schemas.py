"""
Pydantic-схемы для валидации запросов и ответов.
Используются FastAPI для автоматической валидации входных данных и сериализации ответов.
"""

from typing import Optional
from datetime import datetime

from pydantic import BaseModel, Field


# =============================================================================
# СХЕМЫ ДЛЯ СОЗДАНИЯ ОБЪЯВЛЕНИЯ (POST /advertisement)
# =============================================================================

class CreateAdvertisementRequest(BaseModel):
    """
    Схема входных данных для создания нового объявления.
    
    Все поля обязательны, кроме price (по умолчанию 0).
    """
    title: str = Field(..., min_length=1, max_length=200, description="Заголовок объявления")
    description: str = Field(..., min_length=1, description="Описание объявления")
    price: int = Field(default=0, ge=0, description="Цена (неотрицательное число)")
    author: str = Field(..., min_length=1, max_length=100, description="Автор объявления")


class CreateAdvertisementResponse(BaseModel):
    """
    Схема ответа при успешном создании объявления.
    Возвращает ID созданного объявления.
    """
    id: int = Field(..., description="ID созданного объявления")


# =============================================================================
# СХЕМЫ ДЛЯ ПОЛУЧЕНИЯ ОБЪЯВЛЕНИЯ (GET /advertisement/{id})
# =============================================================================

class GetAdvertisementResponse(BaseModel):
    """
    Схема полного ответа с данными объявления.
    Содержит все поля, включая автоматически сгенерированные (id, created_at).
    """
    id: int = Field(..., description="ID объявления")
    title: str = Field(..., description="Заголовок объявления")
    description: str = Field(..., description="Описание объявления")
    price: int = Field(..., description="Цена")
    author: str = Field(..., description="Автор")
    created_at: datetime = Field(..., description="Дата и время создания")


# =============================================================================
# СХЕМЫ ДЛЯ ОБНОВЛЕНИЯ ОБЪЯВЛЕНИЯ (PATCH /advertisement/{id})
# =============================================================================

class UpdateAdvertisementRequest(BaseModel):
    """
    Схема входных данных для частичного обновления объявления.
    
    Все поля опциональны — обновляются только те, которые переданы в запросе.
    Например, можно обновить только title, не затрагивая остальные поля.
    """
    title: Optional[str] = Field(None, min_length=1, max_length=200, description="Новый заголовок")
    description: Optional[str] = Field(None, min_length=1, description="Новое описание")
    price: Optional[int] = Field(None, ge=0, description="Новая цена")
    author: Optional[str] = Field(None, min_length=1, max_length=100, description="Новый автор")


class UpdateAdvertisementResponse(BaseModel):
    """
    Схема ответа с обновлёнными данными объявления.
    """
    id: int = Field(..., description="ID объявления")
    title: str = Field(..., description="Заголовок объявления")
    description: str = Field(..., description="Описание объявления")
    price: int = Field(..., description="Цена")
    author: str = Field(..., description="Автор")
    created_at: datetime = Field(..., description="Дата и время создания")


# =============================================================================
# СХЕМЫ ДЛЯ УДАЛЕНИЯ ОБЪЯВЛЕНИЯ (DELETE /advertisement/{id})
# =============================================================================

class OKResponse(BaseModel):
    """
    Простой ответ при успешном выполнении операции (например, удаление).
    """
    status: str = Field(default="ok", description="Статус операции")


# =============================================================================
# СХЕМА ДЛЯ ПОИСКА ОБЪЯВЛЕНИЙ (GET /advertisement?{query_string})
# =============================================================================

class AdvertisementSearchResponse(BaseModel):
    """
    Схема элемента списка объявлений, найденных по поисковому запросу.
    """
    id: int = Field(..., description="ID объявления")
    title: str = Field(..., description="Заголовок объявления")
    description: str = Field(..., description="Описание объявления")
    price: int = Field(..., description="Цена")
    author: str = Field(..., description="Автор")
    created_at: datetime = Field(..., description="Дата и время создания")
