PYTHON ?= python3
WHEELHOUSE ?= wheelhouse

.PHONY: install test smoke clean
install:
	$(PYTHON) -m pip install --no-index --find-links "$(WHEELHOUSE)" ".[dev]"

test:
	$(PYTHON) -m pytest -q

smoke:
	$(PYTHON) tools/smoke.py
	$(PYTHON) tools/check_links.py

clean:
	$(PYTHON) tools/clean.py
