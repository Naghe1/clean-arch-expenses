import json

from src.application.dtos import (
    BudgetOutput,
    ExpenseItemOutput,
    MonthlySummaryOutput,
    RegisterExpenseOutput,
)
from src.domain.entities import OWNER_NAME


class OutputPresenter:
    def __init__(self, output_format: str = "text") -> None:
        self.output_format = output_format.strip().lower()

    def present_budget(self, data: BudgetOutput) -> str:
        if self.output_format == "json":
            return json.dumps(
                {
                    "owner": OWNER_NAME,
                    "category": data.category,
                    "monthly_limit": str(data.monthly_limit),
                },
                ensure_ascii=False,
                indent=2,
            )
        return (
            f"[{OWNER_NAME}] Presupuesto definido -> "
            f"Categoría: {data.category} | Límite mensual: {data.monthly_limit:.2f} Bs"
        )

    def present_expense_registered(self, data: RegisterExpenseOutput) -> str:
        if self.output_format == "json":
            return json.dumps(
                {
                    "owner": OWNER_NAME,
                    "id": data.id,
                    "amount": str(data.amount),
                    "category": data.category,
                    "description": data.description,
                    "date": data.expense_date.isoformat(),
                    "alert": data.alert,
                },
                ensure_ascii=False,
                indent=2,
            )
        base = (
            f"[{OWNER_NAME}] Gasto registrado (ID: {data.id[:8]}...) -> "
            f"{data.expense_date.isoformat()} | {data.category} | "
            f"{data.amount:.2f} Bs ({data.description})"
        )
        if data.alert:
            base += f"\n  >>> ALERTA DE PRESUPUESTO: {data.alert} <<<"
        return base

    def present_expenses_list(self, items: list[ExpenseItemOutput]) -> str:
        if self.output_format == "json":
            return json.dumps(
                {
                    "owner": OWNER_NAME,
                    "count": len(items),
                    "expenses": [
                        {
                            "id": i.id,
                            "amount": str(i.amount),
                            "category": i.category,
                            "description": i.description,
                            "date": i.expense_date.isoformat(),
                        }
                        for i in items
                    ],
                },
                ensure_ascii=False,
                indent=2,
            )
        header = f"=== Lista de Gastos - {OWNER_NAME} ==="
        if not items:
            return f"{header}\nNo se encontraron gastos registrados para este período."
        lines = [header]
        for i in items:
            lines.append(f"- {i.expense_date.isoformat()} | {i.category:<13} | {i.amount:>7.2f} Bs | {i.description}")
        return "\n".join(lines)

    def present_monthly_summary(self, summary: MonthlySummaryOutput) -> str:
        if self.output_format == "json":
            return json.dumps(
                {
                    "owner": OWNER_NAME,
                    "year": summary.year,
                    "month": summary.month,
                    "categories": [
                        {
                            "category": item.category,
                            "total_spent": str(item.total_spent),
                            "budget": str(item.budget) if item.budget is not None else None,
                            "remaining": str(item.remaining) if item.remaining is not None else None,
                            "status": item.status,
                        }
                        for item in summary.items
                    ],
                },
                ensure_ascii=False,
                indent=2,
            )
        lines = [
            f"=== Resumen Mensual ({summary.month:02d}/{summary.year}) - {OWNER_NAME} ===",
            f"{'Categoría':<15} | {'Gastado':>10} | {'Presupuesto':>11} | {'Restante':>10} | Estado",
            "-" * 72,
        ]
        for item in summary.items:
            budget_str = f"{item.budget:.2f} Bs" if item.budget is not None else "N/A"
            rem_str = f"{item.remaining:.2f} Bs" if item.remaining is not None else "N/A"
            lines.append(
                f"{item.category:<15} | {item.total_spent:>7.2f} Bs | {budget_str:>11} | {rem_str:>10} | {item.status}"
            )
        return "\n".join(lines)

    def present_error(self, message: str) -> str:
        if self.output_format == "json":
            return json.dumps({"owner": OWNER_NAME, "error": message}, ensure_ascii=False, indent=2)
        return f"[ERROR] {message}"
