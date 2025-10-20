import uuid
from abc import ABC, abstractmethod
from typing import Optional

from src.domain.entities.transaction import Transaction

class ITransactionRepository(ABC):
    """Interface for a transaction repository."""

    @abstractmethod
    async def get_by_id(self, transaction_id: uuid.UUID) -> Optional[Transaction]:
        """Retrieves a transaction by its ID."""
        raise NotImplementedError

    @abstractmethod
    async def create(self, transaction: Transaction) -> Transaction:
        """Creates a new transaction."""
        raise NotImplementedError

    @abstractmethod
    async def update(self, transaction: Transaction) -> Transaction:
        """Updates an existing transaction (e.g., its status)."""
        raise NotImplementedError
