
from abc import ABC, abstractmethod
from typing import Self

from src.domain.repositories.account_repository import IAccountRepository
from src.domain.repositories.transaction_repository import ITransactionRepository


class IUnitOfWork(ABC):
    accounts: IAccountRepository
    transactions: ITransactionRepository

    @abstractmethod
    async def __aenter__(self) -> Self:
        ...

    @abstractmethod
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        ...

    @abstractmethod
    async def commit(self):
        ...

    @abstractmethod
    async def rollback(self):
        ...
