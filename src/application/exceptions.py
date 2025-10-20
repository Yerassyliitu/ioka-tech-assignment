
class ApplicationException(Exception):
    """Base class for all application-level exceptions."""
    @property
    def message(self) -> str:
        return "An application error occurred."


class AccountNotFound(ApplicationException):
    """Raised when an account is not found."""
    @property
    def message(self) -> str:
        return "Account not found."


class InsufficientFunds(ApplicationException):
    """Raised when an account has insufficient funds for a transfer."""
    @property
    def message(self) -> str:
        return "Insufficient funds."


class SameAccountTransfer(ApplicationException):
    """Raised when a transfer is attempted to the same account."""
    @property
    def message(self) -> str:
        return "Source and destination accounts cannot be the same."


class CurrencyMismatch(ApplicationException):
    """Raised when transfer currency does not match account currency."""
    @property
    def message(self) -> str:
        return "Account currency does not match transfer currency."

class TransactionNotFound(ApplicationException):
    """Raised when a transaction is not found."""
    @property
    def message(self) -> str:
        return "Transaction not found."
