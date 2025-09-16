.PHONY: help install install-dev run build clean lint format test

help:  ## Show this help message
	@echo "Available commands:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

install:  ## Install the package
	pip install -e .

install-dev:  ## Install development dependencies
	pip install -e ".[dev]"

run:  ## Run the application
	python -m cluster_data_injector

build:  ## Build the package
	python -m build

clean:  ## Clean build artifacts
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info/
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete

lint:  ## Run linting
	ruff check cluster_data_injector/
	mypy cluster_data_injector/

format:  ## Format code
	black cluster_data_injector/
	ruff check --fix cluster_data_injector/

test:  ## Run tests (placeholder)
	@echo "No tests configured yet"


# Windows-specific commands
run-win:  ## Run on Windows
	python -m cluster_data_injector

build-win:  ## Build executable on Windows
	python -m PyInstaller --noconfirm --onefile --windowed \
		--name ClusterDataInjector \
		--icon resources/icon.ico \
		--add-data "config;config" \
		--add-data "resources;resources" \
		--add-data "cluster_data_injector;cluster_data_injector" \
		--distpath . \
		cluster_data_injector/main.py
