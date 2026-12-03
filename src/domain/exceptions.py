class DomainError(Exception):
    """Base exception for domain business rule violations."""


class InvalidAmountError(DomainError):
    """Raised when an expense or budget amount violates business limits."""


class InvalidCategoryError(DomainError):
    """Raised when a category is not in the allowed list."""


class FutureDateError(DomainError):
    """Raised when an expense date is in the future."""
