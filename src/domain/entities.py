import uuid
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal

from src.domain.exceptions import (
    DomainError,
    FutureDateError,
    InvalidAmountError,
    InvalidCategoryError,
)

# Personalización según carnet terminado en 53 (D1 = 3, D2 = 5)
OWNER_NAME = "Nagheli Vedia Nina"
D1 = 3
D2 = 5

ALERT_THRESHOLD_PERCENT = Decimal(70 + D1) / Decimal(100)  # 73% -> 0.73
MAX_SINGLE_EXPENSE = Decimal((D2 + 1) * 100)  # (5 + 1) * 100 = 600 Bs

VALID_CATEGORIES = {
    "alimentacion",
    "transporte",
    "servicios",
    "salud",
    "educacion",
}


@dataclass
class Expense:
    amount: Decimal
    category: str
    description: str
    expense_date: date
    id: str = field(default_factory=lambda: str(uuid.uuid4()))

    def __post_init__(self) -> None:
        self.amount = Decimal(str(self.amount))
        self.category = self.category.strip().lower()
        self.description = self.description.strip()
        self._validate()

    def _validate(self) -> None:
        if self.amount <= Decimal("0"):
            raise InvalidAmountError("El monto del gasto debe ser mayor a 0 Bs.")
        if self.amount > MAX_SINGLE_EXPENSE:
            raise InvalidAmountError(
                f"El monto del gasto no puede superar el máximo permitido de {MAX_SINGLE_EXPENSE} Bs."
            )
        if self.category not in VALID_CATEGORIES:
            raise InvalidCategoryError(
                f"Categoría inválida '{self.category}'. Permitidas: {', '.join(sorted(VALID_CATEGORIES))}."
            )
        if self.expense_date > date.today():
            raise FutureDateError("La fecha del gasto no puede ser futura.")
        if not self.description:
            raise DomainError("La descripción del gasto no puede estar vacía.")


@dataclass
class CategoryBudget:
    category: str
    monthly_limit: Decimal

    def __post_init__(self) -> None:
        self.category = self.category.strip().lower()
        self.monthly_limit = Decimal(str(self.monthly_limit))
        self._validate()

    def _validate(self) -> None:
        if self.category not in VALID_CATEGORIES:
            raise InvalidCategoryError(
                f"Categoría inválida '{self.category}'. Permitidas: {', '.join(sorted(VALID_CATEGORIES))}."
            )
        if self.monthly_limit <= Decimal("0"):
            raise InvalidAmountError("El presupuesto mensual debe ser mayor a 0 Bs.")

    def evaluate_status(self, total_spent: Decimal) -> str:
        """Evaluates spending against the budget and returns the exact status label."""
        if total_spent > self.monthly_limit:
            return "EXCEDIDO"
        if total_spent >= (self.monthly_limit * ALERT_THRESHOLD_PERCENT):
            return "CERCA DEL LÍMITE"
        return "OK"
