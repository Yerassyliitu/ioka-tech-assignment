import uuid
from typing import Optional
from sqlalchemy.orm import Session

from src.domain.entities.account import Account
from src.domain.repositories.account_repository import IAccountRepository
from src.infrastructure.database.models import AccountOrm

class AccountRepository(IAccountRepository):
    def __init__(self, session: Session):
        self.session = session

    async def get_by_id(self, account_id: uuid.UUID) -> Optional[Account]:
        account_orm = self.session.query(AccountOrm).filter(AccountOrm.id == account_id).first()
        if account_orm:
            return Account.model_validate(account_orm)
        return None

    async def get_by_id_for_update(self, account_id: uuid.UUID) -> Optional[Account]:
        account_orm = self.session.query(AccountOrm).filter(AccountOrm.id == account_id).with_for_update().first()
        if account_orm:
            return Account.model_validate(account_orm)
        return None

    async def create(self, account: Account) -> Account:
        account_orm = AccountOrm(**account.model_dump())
        self.session.add(account_orm)
        self.session.flush() # Use flush to get the ID without committing
        return Account.model_validate(account_orm)

    async def update(self, account: Account) -> Account:
        account_orm = self.session.query(AccountOrm).filter(AccountOrm.id == account.id).first()
        if account_orm:
            account_orm.balance = account.balance
            self.session.flush()
            return Account.model_validate(account_orm)
        raise ValueError("Account not found for update") # Or handle as per business logic
