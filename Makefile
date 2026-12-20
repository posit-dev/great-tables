test:
	pytest --cov=great_tables --cov-report=xml

test-no-pandas:
	pytest tests/test_dependencies.py -m "no_pandas"

test-update:
	pytest --snapshot-update

.PHONY: typecheck
typecheck: ## run ty, pyrefly, pyright and mypy (fastest first), with their config in pyproject.toml
	ty check
	pyrefly check
	pyright
	mypy

clean: clean-build clean-pyc clean-test ## remove all build, test, coverage and Python artifacts

.PHONY: install-pre-commit
install-pre-commit: # Install pre-commit hooks
	@uv run pre-commit install

.PHONY: run-pre-commit
run-pre-commit: # Run pre-commit hooks
	@uv run pre-commit run --all-files

clean-build: ## remove build artifacts
	rm -fr build/
	rm -fr dist/
	rm -fr .eggs/
	find . -name '*.egg-info' -exec rm -fr {} +
	find . -name '*.egg' -exec rm -f {} +

clean-pyc: ## remove Python file artifacts
	find . -name '*.pyc' -exec rm -f {} +
	find . -name '*.pyo' -exec rm -f {} +
	find . -name '*~' -exec rm -f {} +
	find . -name '__pycache__' -exec rm -fr {} +

clean-test: ## remove test and coverage artifacts
	rm -fr .tox/
	rm -f .coverage
	rm -fr htmlcov/
	rm -fr .pytest_cache

dist: clean ## builds source and wheel package
	uv build
	ls -l dist

docs-build:
	cd docs \
	  && quartodoc build --verbose \
	  && quarto render

install: dist ## install the package to the active Python's site-packages
	python3 -m pip install --force-reinstall dist/great_tables-*.whl
