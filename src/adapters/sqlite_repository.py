import sqlite3
from datetime import date
from decimal import Decimal

from src.application.interfaces import ExpenseRepository
from src.domain.entities import CategoryBudget, Expense


class SQLiteExpenseRepository(ExpenseRepository):
    def __init__(self, db_path: str = "expenses.db") -> None:
        self.db_path = db_path
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.db_path)

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS budgets (
                    category TEXT PRIMARY KEY,
                    monthly_limit TEXT NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS expenses (
                    id TEXT PRIMARY KEY,
                    amount TEXT NOT NULL,
                    category TEXT NOT NULL,
                    description TEXT NOT NULL,
                    expense_date TEXT NOT NULL
                )
                """
            )

    def save_budget(self, budget: CategoryBudget) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO budgets (category, monthly_limit)
                VALUES (?, ?)
                ON CONFLICT(category) DO UPDATE SET monthly_limit = excluded.monthly_limit
                """,
                (budget.category, str(budget.monthly_limit)),
            )

    def get_budget(self, category: str) -> CategoryBudget | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT category, monthly_limit FROM budgets WHERE category = ?",
                (category.strip().lower(),),
            ).fetchone()
        if row is None:
            return None
        return CategoryBudget(category=row[0], monthly_limit=Decimal(row[1]))

    def save_expense(self, expense: Expense) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO expenses (id, amount, category, description, expense_date)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    expense.id,
                    str(expense.amount),
                    expense.category,
                    expense.description,
                    expense.expense_date.isoformat(),
                ),
            )

    def list_expenses(self, year: int, month: int, category: str | None = None) -> list[Expense]:
        prefix = f"{year:04d}-{month:02d}-%"
        query = "SELECT id, amount, category, description, expense_date FROM expenses WHERE expense_date LIKE ?"
        params: list[str] = [prefix]

        if category is not None:
            query += " AND category = ?"
            params.append(category.strip().lower())

        query += " ORDER BY expense_date ASC"

        with self._connect() as conn:
            rows = conn.execute(query, params).fetchall()

        return [
            Expense(
                id=row[0],
                amount=Decimal(row[1]),
                category=row[2],
                description=row[3],
                expense_date=date.fromisoformat(row[4]),
            )
            for row in rows
        ]
