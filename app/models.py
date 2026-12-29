"""
ORM-модели SQLAlchemy.
Определяет структуру таблиц в базе данных.
"""

from datetime import datetime, timezone

from sqlalchemy import String, Text, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Advertisement(Base):
    """
    ORM-модель для таблицы объявлений.
    
    Каждая запись представляет одно объявление о покупке/продаже.
    """
    __tablename__ = "advertisements"

    # Первичный ключ — автоинкрементный целочисленный ID
    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    # Заголовок объявления (обязательное поле, макс. 200 символов)
    title: Mapped[str] = mapped_column(String(200), nullable=False)

    # Описание объявления (обязательное поле, неограниченная длина)
    description: Mapped[str] = mapped_column(Text, nullable=False)

    # Цена — целое число в минимальных единицах валюты (например, копейки/центы)
    # server_default="0" устанавливает цену по умолчанию равной 0
    price: Mapped[int] = mapped_column(default=0, server_default="0")

    # Автор объявления — имя или ID пользователя
    author: Mapped[str] = mapped_column(String(100), nullable=False)

    # Дата и время создания объявления.
    # server_default=func.now() автоматически устанавливает текущее время при вставке.
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    def to_dict(self) -> dict:
        """
        Преобразует ORM-объект в словарь для сериализации в JSON.
        
        Возвращает:
            Словарь со всеми полями модели, где datetime преобразован в ISO-строку.
        """
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "price": self.price,
            "author": self.author,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
