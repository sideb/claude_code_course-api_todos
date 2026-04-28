VENV   = .venv/bin
PYTHON = $(VENV)/python

.PHONY: install run stop test

install:
	$(PYTHON) -m pip install -r requirements.txt -q

run:
	$(VENV)/uvicorn app.main:app --reload --port 8000

stop:
	@pkill -f "uvicorn app.main:app" 2>/dev/null && echo "API detenida" || echo "API no estaba corriendo"

test:
	$(VENV)/pytest tests/ -v
