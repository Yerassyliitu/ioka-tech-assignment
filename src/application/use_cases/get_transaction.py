
import uuid

from src.application.uow import IUnitOfWork
from src.domain.entities.transaction import Transaction
from src.application.exceptions import TransactionNotFound


class GetTransactionUseCase:
    def __init__(self, uow: IUnitOfWork):
        self.uow = uow

    async def execute(self, transaction_id: uuid.UUID) -> Transaction | None:
        async with self.uow:
            transaction = await self.uow.transactions.get_by_id(transaction_id)
            if not transaction:
                raise TransactionNotFound()
            return transaction
