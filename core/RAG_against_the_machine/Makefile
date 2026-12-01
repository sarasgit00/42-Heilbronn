.PHONY: install run debug clean lint

CMD ?= index

install:
	uv sync

run:
	uv run python -m src $(CMD)

debug:
	uv run python -m pdb -m src $(CMD)

clean:
	rm -rf __pycache__ .mypy_cache
	find src -type d -name "__pycache__" -exec rm -rf {} +
	find src -type f -name "*.pyc" -delete
	find src -type f -name "*.pyo" -delete

lint:
	uv run flake8 src/
	uv run mypy --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs src/
