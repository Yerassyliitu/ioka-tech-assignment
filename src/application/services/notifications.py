
from abc import ABC, abstractmethod

from src.domain.entities.transaction import Transaction


class INotificationService(ABC):
    """An interface for a service that sends notifications."""

    @abstractmethod
    async def send_transaction_update(self, transaction: Transaction):
        """Sends a notification about a transaction status update."""
        raise NotImplementedError


class LoggingNotificationService(INotificationService):
    """A mock notification service that logs messages to the console."""

    async def send_transaction_update(self, transaction: Transaction):
        print(f"[NOTIFICATION] Transaction {transaction.id} status updated to {transaction.status}")
        print(f"Details: {transaction.model_dump_json(indent=2)}")
