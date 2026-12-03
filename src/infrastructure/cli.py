from datetime import date
from decimal import Decimal, InvalidOperation

from src.adapters.presenters import OutputPresenter
from src.application.dtos import (
    ListExpensesInput,
    MonthlySummaryInput,
    RegisterExpenseInput,
    SetBudgetInput,
)
from src.application.use_cases import (
    ListExpensesUseCase,
    MonthlySummaryUseCase,
    RegisterExpenseUseCase,
    SetBudgetUseCase,
)
from src.domain.entities import OWNER_NAME, VALID_CATEGORIES
from src.domain.exceptions import DomainError


class ExpenseCLI:
    def __init__(
        self,
        set_budget_uc: SetBudgetUseCase,
        register_expense_uc: RegisterExpenseUseCase,
        list_expenses_uc: ListExpensesUseCase,
        monthly_summary_uc: MonthlySummaryUseCase,
        presenter: OutputPresenter,
    ) -> None:
        self.set_budget_uc = set_budget_uc
        self.register_expense_uc = register_expense_uc
        self.list_expenses_uc = list_expenses_uc
        self.monthly_summary_uc = monthly_summary_uc
        self.presenter = presenter

    def run(self) -> None:
        print("=" * 60)
        print(f"  SISTEMA DE CONTROL DE GASTOS PERSONALES - {OWNER_NAME}")
        print("=" * 60)

        while True:
            print(f"\nFormato actual: [{self.presenter.output_format.upper()}]")
            print("1. Definir presupuesto mensual por categoría")
            print("2. Registrar un gasto")
            print("3. Listar gastos del mes")
            print("4. Ver resumen mensual")
            print("5. Cambiar formato de salida (Texto / JSON)")
            print("6. Cargar datos de ejemplo")
            print("0. Salir")

            option = input("Selecciona una opción: ").strip()

            if option == "1":
                self._handle_set_budget()
            elif option == "2":
                self._handle_register_expense()
            elif option == "3":
                self._handle_list_expenses()
            elif option == "4":
                self._handle_monthly_summary()
            elif option == "5":
                self._toggle_format()
            elif option == "6":
                self._seed_sample_data()
            elif option == "0":
                print(f"¡Hasta luego, {OWNER_NAME}!")
                break
            else:
                print(self.presenter.present_error("Opción no válida. Intenta de nuevo."))

    def _handle_set_budget(self) -> None:
        print(f"Categorías válidas: {', '.join(sorted(VALID_CATEGORIES))}")
        category = input("Categoría: ").strip()
        amount_str = input("Presupuesto mensual (Bs): ").strip()
        try:
            amount = Decimal(amount_str)
            result = self.set_budget_uc.execute(SetBudgetInput(category=category, monthly_limit=amount))
            print(self.presenter.present_budget(result))
        except InvalidOperation:
            print(self.presenter.present_error("El monto ingresado no es un número válido."))
        except DomainError as exc:
            print(self.presenter.present_error(str(exc)))

    def _handle_register_expense(self) -> None:
        print(f"Categorías válidas: {', '.join(sorted(VALID_CATEGORIES))}")
        category = input("Categoría: ").strip()
        amount_str = input("Monto del gasto (Bs): ").strip()
        description = input("Descripción: ").strip()
        date_str = input("Fecha (YYYY-MM-DD) [Enter para hoy]: ").strip()

        try:
            amount = Decimal(amount_str)
            exp_date = date.today() if not date_str else date.fromisoformat(date_str)
            result = self.register_expense_uc.execute(
                RegisterExpenseInput(
                    amount=amount,
                    category=category,
                    description=description,
                    expense_date=exp_date,
                )
            )
            print(self.presenter.present_expense_registered(result))
        except InvalidOperation:
            print(self.presenter.present_error("El monto ingresado no es un número válido."))
        except ValueError:
            print(self.presenter.present_error("Formato de fecha inválido. Usa YYYY-MM-DD."))
        except DomainError as exc:
            print(self.presenter.present_error(str(exc)))

    def _handle_list_expenses(self) -> None:
        try:
            year = int(input("Año (ej. 2026): ").strip())
            month = int(input("Mes (1-12): ").strip())
            cat = input("Filtrar por categoría [Enter para todas]: ").strip()
            category = cat if cat else None
            results = self.list_expenses_uc.execute(ListExpensesInput(year=year, month=month, category=category))
            print(self.presenter.present_expenses_list(results))
        except ValueError:
            print(self.presenter.present_error("Año y mes deben ser números enteros."))
        except DomainError as exc:
            print(self.presenter.present_error(str(exc)))

    def _handle_monthly_summary(self) -> None:
        try:
            year = int(input("Año (ej. 2026): ").strip())
            month = int(input("Mes (1-12): ").strip())
            summary = self.monthly_summary_uc.execute(MonthlySummaryInput(year=year, month=month))
            print(self.presenter.present_monthly_summary(summary))
        except ValueError:
            print(self.presenter.present_error("Año y mes deben ser números enteros."))
        except DomainError as exc:
            print(self.presenter.present_error(str(exc)))

    def _toggle_format(self) -> None:
        new_fmt = "json" if self.presenter.output_format == "text" else "text"
        self.presenter.output_format = new_fmt
        print(f"Formato cambiado a: {new_fmt.upper()}")

    def _seed_sample_data(self) -> None:
        today = date.today()
        try:
            self.set_budget_uc.execute(SetBudgetInput("alimentacion", Decimal("500")))
            self.set_budget_uc.execute(SetBudgetInput("transporte", Decimal("200")))
            self.set_budget_uc.execute(SetBudgetInput("educacion", Decimal("400")))

            self.register_expense_uc.execute(
                RegisterExpenseInput(Decimal("120"), "alimentacion", "Almuerzo semanal", today)
            )
            self.register_expense_uc.execute(
                RegisterExpenseInput(Decimal("260"), "alimentacion", "Compras supermercado", today)
            )
            self.register_expense_uc.execute(
                RegisterExpenseInput(Decimal("220"), "transporte", "Pasajes interdepartamentales", today)
            )
            self.register_expense_uc.execute(
                RegisterExpenseInput(Decimal("150"), "educacion", "Libros universitarios", today)
            )
            print("Datos de ejemplo cargados correctamente.")
        except DomainError as exc:
            print(self.presenter.present_error(str(exc)))
