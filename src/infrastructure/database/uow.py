
from typing import Self
from sqlalchemy.orm import sessionmaker

from src.application.uow import IUnitOfWork
from src.infrastructure.database.repositories.account_repository import AccountRepository
from src.infrastructure.database.repositories.transaction_repository import TransactionRepository


class SqlAlchemyUnitOfWork(IUnitOfWork):
    def __init__(self, session_factory: sessionmaker):
        self._session_factory = session_factory

    async def __aenter__(self) -> Self:
        self.session = self._session_factory()
        self.accounts = AccountRepository(self.session)
        self.transactions = TransactionRepository(self.session)
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if exc_type:
            await self.rollback()
        else:
            await self.commit()
        self.session.close()

    async def commit(self):
        self.session.commit()

    async def rollback(self):
        self.session.rollback()
