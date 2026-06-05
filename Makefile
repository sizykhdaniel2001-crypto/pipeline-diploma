.PHONY: help up down build test lint

help:
	@echo "Доступные команды:"
	@echo "  up      - Запустить все сервисы"
	@echo "  down    - Остановить все сервисы"
	@echo "  build   - Пересобрать образы"
	@echo "  test    - Запустить тесты"
	@echo "  lint    - Проверка кода"
	@echo "  logs    - Показать логи"

up:
	docker compose up -d
	@echo "Открыть в браузере: http://localhost:8080"

down:
	docker compose down

build:
	docker compose build --no-cache

test:
	cd backend && pytest test_main.py -v --asyncio-mode=auto
	cd ml && pytest test_model.py -v

lint:
	cd backend && ruff check *.py

logs:
	docker compose logs -f