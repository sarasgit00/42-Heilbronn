MAP ?= map.txt
# standard map if theres no map

run:
	python3 main.py $(MAP)

clean:
	rm -rf __pycache__ .mypy_cache

install:
	pip install flake8 mypy

debug:
	python3 -m pdb main.py $(MAP)

lint:
	flake8 .
	mypy .
	mypy --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs .