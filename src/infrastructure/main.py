import os

from src.adapters.memory_repository import InMemoryExpenseRepository
from src.adapters.presenters import OutputPresenter
from src.adapters.sqlite_repository import SQLiteExpenseRepository
from src.application.interfaces import ExpenseRepository
from src.application.use_cases import (
    ListExpensesUseCase,
    MonthlySummaryUseCase,
    RegisterExpenseUseCase,
    SetBudgetUseCase,
)
from src.infrastructure.cli import ExpenseCLI


def build_application() -> ExpenseCLI:
    repo_type = os.getenv("EXPENSE_REPO", "sqlite").strip().lower()
    output_format = os.getenv("EXPENSE_FORMAT", "text").strip().lower()
    db_path = os.getenv("EXPENSE_DB_PATH", "expenses.db").strip()

    repository: ExpenseRepository
    if repo_type == "memory":
        repository = InMemoryExpenseRepository()
    else:
        repository = SQLiteExpenseRepository(db_path=db_path)

    presenter = OutputPresenter(output_format=output_format)

    set_budget_uc = SetBudgetUseCase(repository)
    register_expense_uc = RegisterExpenseUseCase(repository)
    list_expenses_uc = ListExpensesUseCase(repository)
    monthly_summary_uc = MonthlySummaryUseCase(repository)

    return ExpenseCLI(
        set_budget_uc=set_budget_uc,
        register_expense_uc=register_expense_uc,
        list_expenses_uc=list_expenses_uc,
        monthly_summary_uc=monthly_summary_uc,
        presenter=presenter,
    )


if __name__ == "__main__":
    app = build_application()
    app.run()
