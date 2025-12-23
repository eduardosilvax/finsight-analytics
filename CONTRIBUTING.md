# 🤝 Contributing to FinSight Analytics

Thank you for your interest in contributing! This guide will help you get started.

---

## Code of Conduct

Be respectful, inclusive, and constructive. We're all here to learn and build great software.

---

## Development Workflow

### 1. Fork & Clone

```bash
git clone https://github.com/YOUR_USERNAME/finsight-analytics.git
cd finsight-analytics
git remote add upstream https://github.com/ORIGINAL/finsight-analytics.git
```

### 2. Create Branch

```bash
git checkout -b feature/your-feature-name
# or
git checkout -b fix/bug-description
```

### 3. Make Changes

Follow our coding standards (below).

### 4. Test

```bash
# Run tests
poetry run pytest

# Run linting
poetry run ruff check src
poetry run black src --check
```

### 5. Commit

```bash
git add .
git commit -m "feat: add amazing feature"
```

### 6. Push & PR

```bash
git push origin feature/your-feature-name
```

Open a Pull Request on GitHub.

---

## Commit Convention

We use [Conventional Commits](https://www.conventionalcommits.org/):

| Type       | Description                |
| ---------- | -------------------------- |
| `feat`     | New feature                |
| `fix`      | Bug fix                    |
| `docs`     | Documentation only         |
| `style`    | Formatting, no code change |
| `refactor` | Code restructuring         |
| `test`     | Adding tests               |
| `chore`    | Maintenance tasks          |

**Examples:**

```
feat: add document upload endpoint
fix: resolve score calculation error
docs: update API reference
refactor: extract scoring logic to service
```

---

## Coding Standards

### Python Style

- **Formatter**: Black (line length 100)
- **Linter**: Ruff
- **Type Hints**: Required for all functions

```python
# ✅ Good
def calculate_score(customer_id: UUID, options: dict[str, Any] | None = None) -> CreditScore:
    """Calculate credit score for a customer."""
    ...

# ❌ Bad
def calc(id, opts=None):
    ...
```

### Naming Conventions

| Item      | Convention  | Example                |
| --------- | ----------- | ---------------------- |
| Functions | snake_case  | `calculate_score`      |
| Classes   | PascalCase  | `CreditScoringService` |
| Constants | UPPER_SNAKE | `MAX_SCORE`            |
| Files     | snake_case  | `credit_scoring.py`    |

### Imports Order

1. Standard library
2. Third-party packages
3. Local modules

```python
import os
from datetime import datetime

import structlog
from fastapi import FastAPI

from src.api.core.domain import Customer
```

---

## Project Structure

```
src/
├── api/
│   ├── core/           # Business logic (no external deps)
│   │   ├── domain/     # Entities, value objects
│   │   ├── services/   # Use cases
│   │   └── ports/      # Interfaces (ABC)
│   ├── adapters/       # External implementations
│   └── entrypoints/    # HTTP, events, CLI
├── agents/             # LangGraph agents
└── streamlit/          # Dashboard
```

### Hexagonal Architecture Rules

1. **Domain** has no external dependencies
2. **Services** depend only on ports (interfaces)
3. **Adapters** implement ports
4. **Entrypoints** wire everything together

---

## Testing

### Test Structure

```
tests/
├── unit/           # Fast, isolated tests
├── integration/    # Tests with external services
└── e2e/            # End-to-end tests
```

### Writing Tests

```python
# tests/unit/test_credit_scoring.py

import pytest
from src.api.core.services import CreditScoringService

class TestCreditScoringService:
    def test_score_calculation_returns_valid_range(self):
        """Score should be between 0 and 1000."""
        service = CreditScoringService(...)
        score = service.calculate(customer_id)

        assert 0 <= score.score <= 1000
```

### Run Tests

```bash
# All tests
poetry run pytest

# With coverage
poetry run pytest --cov=src

# Specific tests
poetry run pytest tests/unit/test_credit_scoring.py -v
```

---

## Pull Request Checklist

- [ ] Tests pass locally
- [ ] Linting passes (`poetry run ruff check src`)
- [ ] Code is formatted (`poetry run black src`)
- [ ] Documentation updated if needed
- [ ] Commit messages follow convention
- [ ] PR description explains the "why"

---

## Getting Help

- 📖 [Documentation](docs/)
- 💬 [Discussions](https://github.com/OWNER/finsight-analytics/discussions)
- 🐛 [Issues](https://github.com/OWNER/finsight-analytics/issues)

---

**Thank you for contributing! 🎉**
