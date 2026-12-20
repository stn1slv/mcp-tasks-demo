.PHONY: setup test lint format build run clean upgrade-deps

setup:
	uv sync

# No unit tests yet: run the end-to-end demo as a smoke test.
test:
	uv run src/client.py

lint:
	uv run ruff check src
	uv run ruff format --check src

format:
	uv run ruff check --fix src
	uv run ruff format src

build:
	uv build

run: test

clean:
	rm -rf dist .ruff_cache
	find . -type d -name __pycache__ -prune -exec rm -rf {} +

upgrade-deps:
	uv lock --upgrade
	uv sync
