PYTHON ?= python3
VENV := .venv

.PHONY: setup test run
setup:
	$(PYTHON) -m venv $(VENV)
	$(VENV)/bin/python -m pip install --upgrade pip
	$(VENV)/bin/python -m pip install -e '.[test]'

test:
	$(VENV)/bin/python -m pytest -q

run:
	$(VENV)/bin/python -m uvicorn testbed.api:app --host 127.0.0.1 --port 8000
