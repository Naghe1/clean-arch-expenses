# Personal Expense Tracker - Clean Architecture

**Author:** Nagheli Vedia Nina  
**Personalization Parameters (ID ending in `53`):**
- **Alert Threshold (`D1 = 3`):** `70 + 3 = 73%` of the monthly category budget (`CERCA DEL LÍMITE`).
- **Maximum Single Expense (`D2 = 5`):** `(5 + 1) * 100 = 600 Bs`.
- **Allowed Categories:** `alimentacion`, `transporte`, `servicios`, `salud`, `educacion`.

## Required Tool Versions
- **Python:** `3.11+`
- **pytest:** `8.0+` (unit and integration testing)
- **ruff:** `0.4+` (code formatting and linting)
- **import-linter:** `2.0+` (architecture dependency rule verification)
- **SQLite3:** Built-in Python standard library (persistent storage)

## Project Structure

```text
clean-arch-expenses/
├── .github/workflows/ci.yml      # GitHub Actions CI pipeline
├── docs/architecture.md          # Clean Architecture layers diagram
├── src/
│   ├── domain/                   # Pure business entities, rules, and exceptions
│   │   ├── entities.py
│   │   └── exceptions.py
│   ├── application/              # Use cases, DTOs, and repository interface
│   │   ├── dtos.py
│   │   ├── interfaces.py
│   │   └── use_cases.py
│   ├── adapters/                 # Repository implementations and output presenter
│   │   ├── memory_repository.py
│   │   ├── sqlite_repository.py
│   │   └── presenters.py
│   └── infrastructure/           # CLI interface and dependency composition root
│       ├── cli.py
│       └── main.py
├── tests/
│   └── test_expenses.py          # 13 automated unit & integration tests
├── .gitignore
├── .importlinter                 # Architecture layer contract
├── pyproject.toml                # Ruff and Pytest configuration
└── requirements.txt
```

## Setup & Installation

1. Clone the repository and enter the project folder:
   ```bash
   git clone <YOUR_REPOSITORY_URL>
   cd clean-arch-expenses
   ```

2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   # Windows (Git Bash):
   source venv/Scripts/activate
   # Linux/macOS:
   source venv/bin/activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Running the Application

By default, the application uses the persistent **SQLite** repository (`expenses.db`) and **Text** output format:
```bash
python -m src.infrastructure.main
```

You can switch adapters using environment variables without touching core code:
```bash
# Run with in-memory repository and JSON output format
EXPENSE_REPO=memory EXPENSE_FORMAT=json python -m src.infrastructure.main
```

## Quality, Linting & Architecture Checks

- **Format code:** `ruff format .`
- **Run linter:** `ruff check .`
- **Verify Clean Architecture dependency rule:** `lint-imports`
- **Run automated test suite (13 tests):** `pytest -v`