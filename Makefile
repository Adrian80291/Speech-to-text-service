.PHONY: install test lint run build up down fmt

install:
	pip install -r requirements.txt

test:
	python3 tests/run_tests.py

lint:
	@command -v ruff >/dev/null 2>&1 && ruff check app tests || echo "ruff tidak terpasang, lewati lint"

run:
	uvicorn app.main:app --host 0.0.0.0 --port $${PORT:-8080} --reload

build:
	docker compose build

up:
	docker compose up -d --build

down:
	docker compose down
