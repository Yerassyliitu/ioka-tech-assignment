from decimal import Decimal
from abc import ABC, abstractmethod

class ICurrencyConverter(ABC):
    @abstractmethod
    async def get_exchange_rate(self, from_currency: str, to_currency: str) -> Decimal:
        raise NotImplementedError

class MockCurrencyConverter(ICurrencyConverter):
    """A mock currency converter that returns a static exchange rate."""
    async def get_exchange_rate(self, from_currency: str, to_currency: str) -> Decimal:
        if from_currency == "USD" and to_currency == "EUR":
            return Decimal("0.92")
        if from_currency == "EUR" and to_currency == "USD":
            return Decimal("1.08")
        return Decimal("1.0")
