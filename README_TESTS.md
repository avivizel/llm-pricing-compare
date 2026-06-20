# Test Suite Documentation

Comprehensive test suite for the Claude Code Cost Analysis project.

## 📋 Table of Contents

- [Overview](#overview)
- [Test Structure](#test-structure)
- [Installation](#installation)
- [Running Tests](#running-tests)
- [Test Coverage](#test-coverage)
- [Test Categories](#test-categories)
- [Writing Tests](#writing-tests)
- [CI/CD Integration](#cicd-integration)
- [Troubleshooting](#troubleshooting)

## 🎯 Overview

This test suite provides comprehensive coverage for all Python modules in the project:

- **Base Module Tests** (`test_base.py`): 682 lines, 50+ test cases
- **Claude Fetcher Tests** (`test_claude_fetcher.py`): 390 lines, 30+ test cases
- **OpenAI Fetcher Tests** (`test_openai_fetcher.py`): 413 lines, 30+ test cases
- **Gemini Fetcher Tests** (`test_gemini_fetcher.py`): 532 lines, 40+ test cases
- **Update Pricing Tests** (`test_update_pricing.py`): 524 lines, 35+ test cases

**Total: 2,541 lines of test code covering 185+ test scenarios**

## 📁 Test Structure

```
claude-code-cost-analysis/
├── tests/
│   ├── __init__.py              # Test package initialization
│   ├── conftest.py              # Shared fixtures and configuration
│   ├── test_api_models.py       # Unit tests for api_models.py
│   ├── test_api_models_endpoint.py  # GET /api/models HTTP tests
│   ├── test_base.py             # Tests for fetchers/base.py
│   ├── test_claude_fetcher.py   # Tests for fetchers/claude_fetcher.py
│   ├── test_openai_fetcher.py   # Tests for fetchers/openai_fetcher.py
│   ├── test_gemini_fetcher.py   # Tests for fetchers/gemini_fetcher.py
│   ├── test_update_pricing.py   # Tests for update_pricing.py
│   └── frontend/
│       └── pricing-ui.test.js   # Vitest tests for pricing-ui.js
├── api_models.py                # GET /api/models response builder
├── pricing-ui.js                # Extracted load/render UI helpers
├── package.json                 # Vitest frontend test runner
├── vitest.config.js
├── pytest.ini                   # Pytest configuration
├── requirements-test.txt        # Test dependencies
└── README_TESTS.md             # This file
```

## 🔧 Installation

### 1. Install Test Dependencies

```bash
# Install all test dependencies
pip install -r requirements-test.txt

# Or install individually
pip install pytest pytest-cov pytest-mock pytest-timeout pytest-xdist
```

### 2. Verify Installation

```bash
pytest --version
```

Expected output:
```
pytest 7.4.0 (or higher)
```

## 🚀 Running Tests

### Vertical slice (pricing API + UI states)

This repo maps a generic requests/table vertical slice to the cost calculator:

| Generic check | This repo |
|---|---|
| `GET /api/requests` | `GET /api/models` — flattened vendor/model rows from `pricing.json` |
| Response shape | `{ models: [...], count, last_updated }` |
| Empty database | `vendors: {}` → `models: []` |
| Database error | Missing/corrupt JSON → HTTP 500 with `{ error, models: [], count: 0 }` |
| Frontend table | Cost chart rows (`.chart-row`) + provider dropdown |
| Loading / empty / error | See `pricing-ui.js` and `tests/frontend/pricing-ui.test.js` |

**Backend only:**

```bash
python -m pytest tests/test_api_models.py tests/test_api_models_endpoint.py -v
```

**Frontend only:**

```bash
npm install
npm test
```

**Both stacks:**

```bash
pip install -r requirements-test.txt
python -m pytest tests/ -q
npm install && npm test
```

### Run All Tests

```bash
# Run all tests with coverage
pytest

# Run with verbose output
pytest -v

# Run with detailed output
pytest -vv
```

### Run Specific Test Files

```bash
# Run tests for base module
pytest tests/test_base.py

# Run tests for Claude fetcher
pytest tests/test_claude_fetcher.py

# Run tests for OpenAI fetcher
pytest tests/test_openai_fetcher.py

# Run tests for Gemini fetcher
pytest tests/test_gemini_fetcher.py

# Run tests for update_pricing
pytest tests/test_update_pricing.py
```

### Run Specific Test Classes or Functions

```bash
# Run a specific test class
pytest tests/test_base.py::TestFetchPricingPage

# Run a specific test function
pytest tests/test_base.py::TestFetchPricingPage::test_successful_fetch

# Run tests matching a pattern
pytest -k "test_fetch"
```

### Run Tests by Category

```bash
# Run only unit tests
pytest -m unit

# Run only integration tests
pytest -m integration

# Run tests excluding network tests
pytest -m "not network"

# Run tests excluding slow tests
pytest -m "not slow"
```

### Parallel Test Execution

```bash
# Run tests in parallel (faster)
pytest -n auto

# Run with 4 workers
pytest -n 4
```

## 📊 Test Coverage

### Generate Coverage Report

```bash
# Run tests with coverage
pytest --cov=fetchers --cov=update_pricing

# Generate HTML coverage report
pytest --cov=fetchers --cov=update_pricing --cov-report=html

# Open coverage report (Windows)
start htmlcov/index.html

# Open coverage report (Linux/Mac)
open htmlcov/index.html
```

### Coverage Targets

- **Overall Coverage**: Target 90%+
- **Critical Functions**: Target 100%
- **Edge Cases**: Comprehensive coverage

### View Coverage Summary

```bash
# Terminal summary
pytest --cov=fetchers --cov=update_pricing --cov-report=term-missing

# XML report (for CI/CD)
pytest --cov=fetchers --cov=update_pricing --cov-report=xml
```

## 🏷️ Test Categories

Tests are organized using pytest markers:

### Unit Tests (`@pytest.mark.unit`)
- Test individual functions in isolation
- Fast execution
- No external dependencies
- Mock all I/O operations

### Integration Tests (`@pytest.mark.integration`)
- Test multiple components together
- Test complete workflows
- May use temporary files

### Network Tests (`@pytest.mark.network`)
- Require network access
- Test real URL structures
- Disabled by default
- Run with: `pytest --run-network`

### Slow Tests (`@pytest.mark.slow`)
- Tests that take significant time
- Disabled by default in quick runs
- Run with: `pytest --run-slow`

## ✍️ Writing Tests

### Test Naming Conventions

```python
# Test files: test_*.py
# Test classes: Test*
# Test functions: test_*

class TestFetchPricingPage:
    def test_successful_fetch(self):
        """Test successful page fetch returns BeautifulSoup object."""
        pass
    
    def test_fetch_timeout_error(self):
        """Test handling of request timeout."""
        pass
```

### Using Fixtures

```python
def test_with_mock_response(mock_response):
    """Use shared fixture from conftest.py"""
    assert mock_response.status_code == 200

def test_with_sample_data(sample_claude_pricing):
    """Use sample pricing data fixture"""
    assert "models" in sample_claude_pricing
```

### Mocking External Dependencies

```python
def test_fetch_with_mock(monkeypatch):
    """Mock external HTTP requests"""
    mock_get = Mock(return_value=mock_response)
    monkeypatch.setattr("requests.get", mock_get)
    
    result = fetch_pricing_page("https://example.com")
    assert result is not None
```

### Testing Exceptions

```python
def test_handles_error(monkeypatch):
    """Test error handling"""
    def raise_error(*args, **kwargs):
        raise ValueError("Test error")
    
    monkeypatch.setattr("module.function", raise_error)
    
    result = function_under_test()
    assert result is None
```

## 🔄 CI/CD Integration

### GitHub Actions Example

```yaml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.11'
    
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
        pip install -r requirements-test.txt
    
    - name: Run tests with coverage
      run: |
        pytest --cov=fetchers --cov=update_pricing --cov-report=xml
    
    - name: Upload coverage to Codecov
      uses: codecov/codecov-action@v3
      with:
        file: ./coverage.xml
```

### GitLab CI Example

```yaml
test:
  image: python:3.11
  script:
    - pip install -r requirements.txt
    - pip install -r requirements-test.txt
    - pytest --cov=fetchers --cov=update_pricing --cov-report=term
  coverage: '/TOTAL.*\s+(\d+%)$/'
```

### Pre-commit Hook

Create `.git/hooks/pre-commit`:

```bash
#!/bin/bash
echo "Running tests..."
pytest -x
if [ $? -ne 0 ]; then
    echo "Tests failed. Commit aborted."
    exit 1
fi
```

Make it executable:
```bash
chmod +x .git/hooks/pre-commit
```

## 🐛 Troubleshooting

### Common Issues

#### Import Errors

**Problem**: `ModuleNotFoundError: No module named 'fetchers'`

**Solution**: Run tests from the project root directory:
```bash
cd claude-code-cost-analysis
pytest
```

#### Fixture Not Found

**Problem**: `fixture 'mock_response' not found`

**Solution**: Ensure `conftest.py` is in the `tests/` directory and properly configured.

#### Coverage Not Working

**Problem**: Coverage shows 0% or incorrect values

**Solution**: Ensure you're running from the correct directory and using proper paths:
```bash
pytest --cov=fetchers --cov=update_pricing --cov-report=term-missing
```

#### Tests Hanging

**Problem**: Tests hang indefinitely

**Solution**: Use timeout marker or pytest-timeout:
```bash
pytest --timeout=30
```

#### Windows Path Issues

**Problem**: Path-related test failures on Windows

**Solution**: Use `pathlib.Path` for cross-platform compatibility:
```python
from pathlib import Path
test_file = Path("tests") / "test_data.json"
```

### Debug Mode

Run tests with debugging output:

```bash
# Show print statements
pytest -s

# Show local variables on failure
pytest -l

# Drop into debugger on failure
pytest --pdb

# Show full traceback
pytest --tb=long
```

### Verbose Logging

Enable detailed logging during tests:

```bash
# Show all log output
pytest --log-cli-level=DEBUG

# Show only INFO and above
pytest --log-cli-level=INFO
```

## 📈 Test Metrics

### Current Coverage

Run this command to see current coverage:

```bash
pytest --cov=fetchers --cov=update_pricing --cov-report=term-missing
```

### Expected Results

- **Total Tests**: 185+
- **Execution Time**: < 5 seconds (without network tests)
- **Coverage**: 90%+ for all modules

### Performance Benchmarks

```bash
# Measure test execution time
pytest --durations=10

# Profile slow tests
pytest --durations=0
```

## 🎓 Best Practices

1. **Write Tests First**: Follow TDD when adding new features
2. **Keep Tests Isolated**: Each test should be independent
3. **Use Descriptive Names**: Test names should explain what they test
4. **Mock External Dependencies**: Don't rely on network or file system
5. **Test Edge Cases**: Include boundary conditions and error scenarios
6. **Maintain Test Data**: Keep fixtures up-to-date with code changes
7. **Run Tests Frequently**: Run tests before committing
8. **Review Coverage**: Aim for high coverage but focus on critical paths
9. **Document Complex Tests**: Add comments for non-obvious test logic
10. **Keep Tests Fast**: Optimize slow tests or mark them appropriately

## 📚 Additional Resources

- [Pytest Documentation](https://docs.pytest.org/)
- [Pytest-cov Documentation](https://pytest-cov.readthedocs.io/)
- [Python Testing Best Practices](https://docs.python-guide.org/writing/tests/)
- [Test-Driven Development](https://en.wikipedia.org/wiki/Test-driven_development)

## 🤝 Contributing

When adding new features:

1. Write tests for new functionality
2. Ensure all tests pass: `pytest`
3. Check coverage: `pytest --cov`
4. Update this documentation if needed
5. Run tests in CI/CD pipeline

## 📝 License

Tests are part of the Claude Code Cost Analysis project and follow the same license.

---

**Last Updated**: 2024-06-20

**Maintained By**: Development Team

For questions or issues, please open a GitHub issue or contact the maintainers.