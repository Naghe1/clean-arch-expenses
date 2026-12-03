# Clean Architecture Diagram - Personal Expense Tracker

```mermaid
flowchart TB
    subgraph Infrastructure ["4. Infrastructure Layer (src/infrastructure)"]
        MAIN[main.py - Composition Root]
        CLI[cli.py - Interactive Console UI]
    end

    subgraph Adapters ["3. Interface Adapters Layer (src/adapters)"]
        MEM[InMemoryExpenseRepository]
        SQL[SQLiteExpenseRepository]
        PRES[OutputPresenter - Text & JSON]
    end

    subgraph Application ["2. Application Layer (src/application)"]
        UC1[SetBudgetUseCase]
        UC2[RegisterExpenseUseCase]
        UC3[ListExpensesUseCase]
        UC4[MonthlySummaryUseCase]
        REPO_IF[["ExpenseRepository (Interface / Port)"]]
        DTOS[Input & Output DTOs]
    end

    subgraph Domain ["1. Domain Layer (src/domain)"]
        ENT[Expense & CategoryBudget Entities]
        RULES["Business Rules (D1=3 -> 73% Alert, D2=5 -> Max 600 Bs)"]
        EXC[Domain Exceptions]
    end

    MAIN --> CLI
    MAIN --> MEM
    MAIN --> SQL
    MAIN --> PRES
    MAIN --> UC1 & UC2 & UC3 & UC4

    CLI --> UC1 & UC2 & UC3 & UC4
    CLI --> PRES

    MEM -. implements .-> REPO_IF
    SQL -. implements .-> REPO_IF

    UC1 & UC2 & UC3 & UC4 --> REPO_IF
    UC1 & UC2 & UC3 & UC4 --> DTOS
    UC1 & UC2 & UC3 & UC4 --> ENT

    ENT --> RULES
    ENT --> EXC
```