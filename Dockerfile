FROM python:3.11.8-slim-bookworm

# Устанавливаем системные зависимости для компиляции asyncpg
RUN apt-get update && apt-get install -y \
    libpq-dev \
    gcc \
    python3-dev \
    && rm -rf /var/lib/apt/lists/*

# Копируем файл зависимостей и устанавливаем Python-пакеты
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Устанавливаем рабочую директорию на уровень выше
WORKDIR /src

# Копируем код приложения
COPY ./app /src/app

# Открываем порт для uvicorn
EXPOSE 80

# Запускаем сервер
CMD ["uvicorn", "app.app:app", "--host", "0.0.0.0", "--port", "80"]
