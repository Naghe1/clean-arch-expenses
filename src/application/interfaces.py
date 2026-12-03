from abc import ABC, abstractmethod

from src.domain.entities import CategoryBudget, Expense


class ExpenseRepository(ABC):
    @abstractmethod
    def save_budget(self, budget: CategoryBudget) -> None:
        """Saves or updates the monthly budget for a category."""

    @abstractmethod
    def get_budget(self, category: str) -> CategoryBudget | None:
        """Retrieves the budget for a specific category, or None if not set."""

    @abstractmethod
    def save_expense(self, expense: Expense) -> None:
        """Persists a new expense."""

    @abstractmethod
    def list_expenses(self, year: int, month: int, category: str | None = None) -> list[Expense]:
        """Lists expenses for a given year and month, optionally filtered by category."""
