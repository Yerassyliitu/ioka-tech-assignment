from pydantic import BaseModel

from src.domain.entities.account import Account
from src.application.uow import IUnitOfWork

class CreateAccountDTO(BaseModel):
    user_id: str
    currency: str

class CreateAccountUseCase:
    def __init__(self, uow: IUnitOfWork):
        self.uow = uow

    async def execute(self, account_dto: CreateAccountDTO) -> Account:
        async with self.uow:
            account = Account(user_id=account_dto.user_id, currency=account_dto.currency.upper())
            created_account = await self.uow.accounts.create(account)
            await self.uow.commit()
            return created_account
