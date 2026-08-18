.PHONY: venv activate install clean

VENV := .venv
PYTHON := $(VENV)/bin/python
PIP := $(VENV)/bin/pip

venv:
	python3.13 -m venv $(VENV)
	@echo "Virtual environment created at $(VENV)/"
	@echo "Run: source $(VENV)/bin/activate"

install: venv
	$(PIP) install --upgrade pip
	@if [ -f requirements.txt ]; then $(PIP) install -r requirements.txt; fi

clean:
	rm -rf $(VENV)
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -name "*.pyc" -delete

lab:
	.venv/bin/jupyter-lab

freeze:
	.venv/bin/pip freeze > requirements.txt

app:
	.venv/bin/python app.py