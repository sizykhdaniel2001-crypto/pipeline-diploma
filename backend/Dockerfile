# ============================================================
# Этап 1: Установка зависимостей (Builder Stage)
# ============================================================
FROM python:3.11-slim AS builder

# Устанавливаем системные зависимости для компиляции пакетов
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Копируем и устанавливаем Python-зависимости
COPY requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt

# ============================================================
# Этап 2: Финальный образ (Runtime Stage)
# ============================================================
FROM python:3.11-slim

# Создаём непривилегированного пользователя (безопасность)
RUN groupadd -r appgroup && \
    useradd -r -g appgroup -d /app -s /sbin/nologin appuser

WORKDIR /app

# Копируем установленные зависимости из builder-образа
COPY --from=builder /root/.local /home/appuser/.local

# Копируем исходный код
COPY main.py .

# Настройка окружения
ENV PATH=/home/appuser/.local/bin:$PATH
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# Переключаем права на непривилегированного пользователя
RUN chown -R appuser:appgroup /app
USER appuser

# Документируем порт
EXPOSE 8000

# Healthcheck — проверяем работоспособность приложения
HEALTHCHECK --interval=30s --timeout=10s --start-period=15s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/api/health')" || exit 1

# Команда запуска
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--log-level", "info"]