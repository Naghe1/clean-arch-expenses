from src.application.interfaces import ExpenseRepository
from src.domain.entities import CategoryBudget, Expense


class InMemoryExpenseRepository(ExpenseRepository):
    def __init__(self) -> None:
        self._budgets: dict[str, CategoryBudget] = {}
        self._expenses: list[Expense] = []

    def save_budget(self, budget: CategoryBudget) -> None:
        self._budgets[budget.category] = budget

    def get_budget(self, category: str) -> CategoryBudget | None:
        return self._budgets.get(category.strip().lower())

    def save_expense(self, expense: Expense) -> None:
        self._expenses.append(expense)

    def list_expenses(self, year: int, month: int, category: str | None = None) -> list[Expense]:
        result = [e for e in self._expenses if e.expense_date.year == year and e.expense_date.month == month]
        if category is not None:
            norm_cat = category.strip().lower()
            result = [e for e in result if e.category == norm_cat]
        return sorted(result, key=lambda e: e.expense_date)
