NAME=CALL_ME_MAYBE

# cache ordner auf goinfre setzen, damit das speicherlimit nicht exceeded wird
export HF_HOME := $(HOME)/goinfre/hf_cache
export UV_CACHE_DIR := $(HOME)/goinfre/uv_cache
export PIP_CACHE_DIR := $(HOME)/goinfre/pip_cache
export TMPDIR := $(HOME)/goinfre/tmp

install:
	mkdir -p $(HF_HOME) $(UV_CACHE_DIR) $(PIP_CACHE_DIR) $(TMPDIR)
	uv sync

run:
	uv run python -m src

debug:
	uv run python -u -m src --input data/input/function_calling_tests.json \
		--functions_definition data/input/functions_definition.json \
		--output data/output/function_calling_results.json

clean:
	rm -rf .venv data/output
	rm -rf .mypy_cache src/.mypy_cache
	rm -rf __pycache__ src/__pycache__ llm_sdk/llm_sdk/__pycache__

lint:
	uv run flake8 src
	uv run mypy src --follow-imports=silent --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

lint-strict:
	uv run flake8 src
	uv run mypy src --follow-imports=silent --ignore-missing-imports --strict

.PHONY: install run debug clean lint lint-strict

# uv is a very fast python package manager
# why uv? because if u install python libraries with pip install torch it will take too long
# and it could bring mistakes. uv is a modern and very fast tool that creates a venv and downloads packages very fast
# -m meand Module, usually u start a script with src/__main__.py but if u write -m src it means:
# hey python, handle the directory src like a project(a module) and search for the main file (__main__.py)
# to start it