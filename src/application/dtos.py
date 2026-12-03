from dataclasses import dataclass
from datetime import date
from decimal import Decimal


@dataclass
class SetBudgetInput:
    category: str
    monthly_limit: Decimal


@dataclass
class BudgetOutput:
    category: str
    monthly_limit: Decimal


@dataclass
class RegisterExpenseInput:
    amount: Decimal
    category: str
    description: str
    expense_date: date


@dataclass
class RegisterExpenseOutput:
    id: str
    amount: Decimal
    category: str
    description: str
    expense_date: date
    alert: str | None  # None, "CERCA DEL LÍMITE", o "EXCEDIDO"


@dataclass
class ListExpensesInput:
    year: int
    month: int
    category: str | None = None


@dataclass
class ExpenseItemOutput:
    id: str
    amount: Decimal
    category: str
    description: str
    expense_date: date


@dataclass
class MonthlySummaryInput:
    year: int
    month: int


@dataclass
class CategorySummaryItem:
    category: str
    total_spent: Decimal
    budget: Decimal | None
    remaining: Decimal | None
    status: str  # "OK", "CERCA DEL LÍMITE", "EXCEDIDO", o "SIN PRESUPUESTO"


@dataclass
class MonthlySummaryOutput:
    year: int
    month: int
    items: list[CategorySummaryItem]
