import uuid
from abc import ABC, abstractmethod
from typing import Optional

from src.domain.entities.account import Account

class IAccountRepository(ABC):
    """Interface for an account repository."""

    @abstractmethod
    async def get_by_id(self, account_id: uuid.UUID) -> Optional[Account]:
        """Retrieves an account by its ID."""
        raise NotImplementedError

    @abstractmethod
    async def get_by_id_for_update(self, account_id: uuid.UUID) -> Optional[Account]:
        """Retrieves an account by its ID with a lock for update."""
        raise NotImplementedError

    @abstractmethod
    async def create(self, account: Account) -> Account:
        """Creates a new account."""
        raise NotImplementedError

    @abstractmethod
    async def update(self, account: Account) -> Account:
        """Updates an existing account (e.g., its balance)."""
        raise NotImplementedError
