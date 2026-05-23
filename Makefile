.PHONY: install test lint clean help

install:
	pip install -e .

test:
	python -m pytest tests/ -v

lint:
	python -m py_compile codegraph_pilot/cli.py
	python -m py_compile codegraph_pilot/graph/engine.py
	python -m py_compile codegraph_pilot/graph/models.py
	python -m py_compile codegraph_pilot/parser/python_parser.py
	python -m py_compile codegraph_pilot/parser/js_parser.py
	python -m py_compile codegraph_pilot/search/engine.py
	python -m py_compile codegraph_pilot/impact/predictor.py
	python -m py_compile codegraph_pilot/export/json_exporter.py
	python -m py_compile codegraph_pilot/export/markdown_exporter.py
	python -m py_compile codegraph_pilot/export/html_exporter.py
	python -m py_compile codegraph_pilot/utils/file_scanner.py
	python -m py_compile codegraph_pilot/utils/stats.py
	python -m unittest discover -s tests -v

clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .codegraph -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	find . -type f -name "codegraph_export.*" -delete 2>/dev/null || true
	rm -rf build/ dist/ *.egg-info/ 2>/dev/null || true

help:
	@echo "CodeGraph-Pilot Makefile"
	@echo ""
	@echo "  make install  - Install the package in development mode"
	@echo "  make test     - Run tests with pytest"
	@echo "  make lint     - Compile-check all Python files and run unittest"
	@echo "  make clean    - Remove generated files and caches"
	@echo "  make help     - Show this help message"
