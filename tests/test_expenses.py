from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

import pytest

from src.adapters.memory_repository import InMemoryExpenseRepository
from src.adapters.sqlite_repository import SQLiteExpenseRepository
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
from src.domain.exceptions import (
    DomainError,
    FutureDateError,
    InvalidAmountError,
    InvalidCategoryError,
)


@pytest.fixture
def repo() -> InMemoryExpenseRepository:
    return InMemoryExpenseRepository()


def test_01_reject_zero_or_negative_expense_amount(repo: InMemoryExpenseRepository) -> None:
    uc = RegisterExpenseUseCase(repo)
    with pytest.raises(InvalidAmountError):
        uc.execute(RegisterExpenseInput(Decimal("0"), "alimentacion", "Almuerzo", date.today()))
    with pytest.raises(InvalidAmountError):
        uc.execute(RegisterExpenseInput(Decimal("-50"), "alimentacion", "Almuerzo", date.today()))


def test_02_reject_expense_above_max_limit_600(repo: InMemoryExpenseRepository) -> None:
    uc = RegisterExpenseUseCase(repo)
    with pytest.raises(InvalidAmountError):
        uc.execute(RegisterExpenseInput(Decimal("600.01"), "salud", "Consulta", date.today()))


def test_03_accept_expense_at_exact_max_limit_600(repo: InMemoryExpenseRepository) -> None:
    uc = RegisterExpenseUseCase(repo)
    res = uc.execute(RegisterExpenseInput(Decimal("600"), "salud", "Análisis", date.today()))
    assert res.amount == Decimal("600")


def test_04_reject_invalid_category(repo: InMemoryExpenseRepository) -> None:
    uc = RegisterExpenseUseCase(repo)
    with pytest.raises(InvalidCategoryError):
        uc.execute(RegisterExpenseInput(Decimal("50"), "videojuegos", "Juego", date.today()))


def test_05_reject_future_expense_date(repo: InMemoryExpenseRepository) -> None:
    uc = RegisterExpenseUseCase(repo)
    tomorrow = date.today() + timedelta(days=1)
    with pytest.raises(FutureDateError):
        uc.execute(RegisterExpenseInput(Decimal("30"), "transporte", "Taxi", tomorrow))


def test_06_reject_empty_description(repo: InMemoryExpenseRepository) -> None:
    uc = RegisterExpenseUseCase(repo)
    with pytest.raises(DomainError):
        uc.execute(RegisterExpenseInput(Decimal("25"), "servicios", "   ", date.today()))


def test_07_register_expense_without_budget_has_no_alert(repo: InMemoryExpenseRepository) -> None:
    uc = RegisterExpenseUseCase(repo)
    res = uc.execute(RegisterExpenseInput(Decimal("100"), "servicios", "Internet", date.today()))
    assert res.alert is None


def test_08_register_expense_triggers_near_limit_alert_at_73_percent(
    repo: InMemoryExpenseRepository,
) -> None:
    SetBudgetUseCase(repo).execute(SetBudgetInput("alimentacion", Decimal("1000")))
    uc = RegisterExpenseUseCase(repo)

    res1 = uc.execute(RegisterExpenseInput(Decimal("500"), "alimentacion", "Mercado", date.today()))
    assert res1.alert is None

    # 500 + 230 = 730 (exactamente 73% de 1000)
    res2 = uc.execute(RegisterExpenseInput(Decimal("230"), "alimentacion", "Cena", date.today()))
    assert res2.alert == "CERCA DEL LÍMITE"


def test_09_register_expense_triggers_exceeded_alert_and_still_saves(
    repo: InMemoryExpenseRepository,
) -> None:
    SetBudgetUseCase(repo).execute(SetBudgetInput("transporte", Decimal("200")))
    uc = RegisterExpenseUseCase(repo)

    res = uc.execute(RegisterExpenseInput(Decimal("250"), "transporte", "Viaje", date.today()))
    assert res.alert == "EXCEDIDO"

    listed = ListExpensesUseCase(repo).execute(ListExpensesInput(date.today().year, date.today().month, "transporte"))
    assert len(listed) == 1


def test_10_list_expenses_with_optional_category_filter(repo: InMemoryExpenseRepository) -> None:
    uc = RegisterExpenseUseCase(repo)
    today = date.today()
    uc.execute(RegisterExpenseInput(Decimal("40"), "alimentacion", "Pan", today))
    uc.execute(RegisterExpenseInput(Decimal("80"), "educacion", "Cuadernos", today))

    all_items = ListExpensesUseCase(repo).execute(ListExpensesInput(today.year, today.month))
    assert len(all_items) == 2

    edu_items = ListExpensesUseCase(repo).execute(ListExpensesInput(today.year, today.month, "educacion"))
    assert len(edu_items) == 1
    assert edu_items[0].description == "Cuadernos"


def test_11_monthly_summary_calculates_all_statuses(repo: InMemoryExpenseRepository) -> None:
    SetBudgetUseCase(repo).execute(SetBudgetInput("alimentacion", Decimal("500")))
    SetBudgetUseCase(repo).execute(SetBudgetInput("transporte", Decimal("200")))
    SetBudgetUseCase(repo).execute(SetBudgetInput("educacion", Decimal("300")))

    today = date.today()
    reg = RegisterExpenseUseCase(repo)
    reg.execute(RegisterExpenseInput(Decimal("100"), "alimentacion", "Café", today))  # OK
    reg.execute(RegisterExpenseInput(Decimal("150"), "transporte", "Bus", today))  # 75% -> CERCA DEL LÍMITE
    reg.execute(RegisterExpenseInput(Decimal("350"), "educacion", "Curso", today))  # >100% -> EXCEDIDO
    reg.execute(RegisterExpenseInput(Decimal("90"), "salud", "Farmacia", today))  # SIN PRESUPUESTO

    summary = MonthlySummaryUseCase(repo).execute(MonthlySummaryInput(today.year, today.month))
    by_cat = {item.category: item for item in summary.items}

    assert by_cat["alimentacion"].status == "OK"
    assert by_cat["alimentacion"].remaining == Decimal("400")
    assert by_cat["transporte"].status == "CERCA DEL LÍMITE"
    assert by_cat["educacion"].status == "EXCEDIDO"
    assert by_cat["salud"].status == "SIN PRESUPUESTO"
    assert by_cat["servicios"].status == "SIN PRESUPUESTO"


def test_12_budget_update_overwrites_previous_limit(repo: InMemoryExpenseRepository) -> None:
    set_uc = SetBudgetUseCase(repo)
    set_uc.execute(SetBudgetInput("servicios", Decimal("300")))
    updated = set_uc.execute(SetBudgetInput("servicios", Decimal("450")))
    assert updated.monthly_limit == Decimal("450")


def test_13_integration_sqlite_repository_persists_across_instances(tmp_path: Path) -> None:
    db_file = str(tmp_path / "test_persist.db")

    # Primera instancia: guarda presupuesto y gasto
    repo1 = SQLiteExpenseRepository(db_path=db_file)
    SetBudgetUseCase(repo1).execute(SetBudgetInput("alimentacion", Decimal("400")))
    RegisterExpenseUseCase(repo1).execute(
        RegisterExpenseInput(Decimal("125"), "alimentacion", "Almuerzo", date.today())
    )

    # Segunda instancia (simula reinicio del sistema): lee desde el mismo archivo SQLite
    repo2 = SQLiteExpenseRepository(db_path=db_file)
    summary = MonthlySummaryUseCase(repo2).execute(MonthlySummaryInput(date.today().year, date.today().month))
    alim = next(i for i in summary.items if i.category == "alimentacion")

    assert alim.budget == Decimal("400")
    assert alim.total_spent == Decimal("125")
    assert alim.remaining == Decimal("275")
    assert alim.status == "OK"
