import uuid
from typing import Optional
from sqlalchemy.orm import Session

from src.domain.entities.transaction import Transaction
from src.domain.repositories.transaction_repository import ITransactionRepository
from src.infrastructure.database.models import TransactionOrm

class TransactionRepository(ITransactionRepository):
    def __init__(self, session: Session):
        self.session = session

    async def get_by_id(self, transaction_id: uuid.UUID) -> Optional[Transaction]:
        transaction_orm = self.session.query(TransactionOrm).filter(TransactionOrm.id == transaction_id).first()
        if transaction_orm:
            return Transaction.model_validate(transaction_orm)
        return None

    async def create(self, transaction: Transaction) -> Transaction:
        transaction_orm = TransactionOrm(**transaction.model_dump())
        self.session.add(transaction_orm)
        self.session.flush()
        return Transaction.model_validate(transaction_orm)

    async def update(self, transaction: Transaction) -> Transaction:
        transaction_orm = self.session.query(TransactionOrm).filter(TransactionOrm.id == transaction.id).first()
        if transaction_orm:
            transaction_orm.status = transaction.status
            transaction_orm.updated_at = transaction.updated_at
            self.session.flush()
            return Transaction.model_validate(transaction_orm)
        raise ValueError("Transaction not found for update")
