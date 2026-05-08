"""Configuration for pytest."""

import pytest

# Markers for different test types
pytest.mark.slow = pytest.mark.slow  # Slow tests
pytest.mark.integration = pytest.mark.integration  # Integration tests
pytest.mark.unit = pytest.mark.unit  # Unit tests
