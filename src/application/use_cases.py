from decimal import Decimal

from src.application.dtos import (
    BudgetOutput,
    CategorySummaryItem,
    ExpenseItemOutput,
    ListExpensesInput,
    MonthlySummaryInput,
    MonthlySummaryOutput,
    RegisterExpenseInput,
    RegisterExpenseOutput,
    SetBudgetInput,
)
from src.application.interfaces import ExpenseRepository
from src.domain.entities import VALID_CATEGORIES, CategoryBudget, Expense
from src.domain.exceptions import DomainError, InvalidCategoryError


class SetBudgetUseCase:
    def __init__(self, repository: ExpenseRepository) -> None:
        self.repository = repository

    def execute(self, data: SetBudgetInput) -> BudgetOutput:
        budget = CategoryBudget(category=data.category, monthly_limit=data.monthly_limit)
        self.repository.save_budget(budget)
        return BudgetOutput(category=budget.category, monthly_limit=budget.monthly_limit)


class RegisterExpenseUseCase:
    def __init__(self, repository: ExpenseRepository) -> None:
        self.repository = repository

    def execute(self, data: RegisterExpenseInput) -> RegisterExpenseOutput:
        expense = Expense(
            amount=data.amount,
            category=data.category,
            description=data.description,
            expense_date=data.expense_date,
        )
        self.repository.save_expense(expense)

        alert: str | None = None
        budget = self.repository.get_budget(expense.category)

        if budget is not None:
            month_expenses = self.repository.list_expenses(
                year=expense.expense_date.year,
                month=expense.expense_date.month,
                category=expense.category,
            )
            total_spent = sum((e.amount for e in month_expenses), Decimal("0"))
            status = budget.evaluate_status(total_spent)
            if status in ("CERCA DEL LÍMITE", "EXCEDIDO"):
                alert = status

        return RegisterExpenseOutput(
            id=expense.id,
            amount=expense.amount,
            category=expense.category,
            description=expense.description,
            expense_date=expense.expense_date,
            alert=alert,
        )


class ListExpensesUseCase:
    def __init__(self, repository: ExpenseRepository) -> None:
        self.repository = repository

    def execute(self, data: ListExpensesInput) -> list[ExpenseItemOutput]:
        if not (1 <= data.month <= 12):
            raise DomainError("El mes debe estar entre 1 y 12.")

        normalized_category: str | None = None
        if data.category is not None:
            normalized_category = data.category.strip().lower()
            if normalized_category not in VALID_CATEGORIES:
                raise InvalidCategoryError(
                    f"Categoría inválida '{normalized_category}'. Permitidas: {', '.join(sorted(VALID_CATEGORIES))}."
                )

        expenses = self.repository.list_expenses(year=data.year, month=data.month, category=normalized_category)
        return [
            ExpenseItemOutput(
                id=e.id,
                amount=e.amount,
                category=e.category,
                description=e.description,
                expense_date=e.expense_date,
            )
            for e in expenses
        ]


class MonthlySummaryUseCase:
    def __init__(self, repository: ExpenseRepository) -> None:
        self.repository = repository

    def execute(self, data: MonthlySummaryInput) -> MonthlySummaryOutput:
        if not (1 <= data.month <= 12):
            raise DomainError("El mes debe estar entre 1 y 12.")

        items: list[CategorySummaryItem] = []
        for category in sorted(VALID_CATEGORIES):
            expenses = self.repository.list_expenses(year=data.year, month=data.month, category=category)
            total_spent = sum((e.amount for e in expenses), Decimal("0"))
            budget = self.repository.get_budget(category)

            if budget is None:
                items.append(
                    CategorySummaryItem(
                        category=category,
                        total_spent=total_spent,
                        budget=None,
                        remaining=None,
                        status="SIN PRESUPUESTO",
                    )
                )
            else:
                remaining = budget.monthly_limit - total_spent
                status = budget.evaluate_status(total_spent)
                items.append(
                    CategorySummaryItem(
                        category=category,
                        total_spent=total_spent,
                        budget=budget.monthly_limit,
                        remaining=remaining,
                        status=status,
                    )
                )

        return MonthlySummaryOutput(year=data.year, month=data.month, items=items)
