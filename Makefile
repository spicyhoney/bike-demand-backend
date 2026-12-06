.PHONY: install-test test-pytest

install-test:
	python -m pip install ".[test]"

test-pytest:
	python -m pytest
