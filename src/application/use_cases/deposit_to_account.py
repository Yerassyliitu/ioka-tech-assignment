import uuid
from decimal import Decimal
from pydantic import BaseModel, Field

from src.domain.entities.account import Account
from src.application.uow import IUnitOfWork
from src.application.exceptions import AccountNotFound


class DepositToAccountDTO(BaseModel):
    amount: Decimal = Field(..., gt=0)


class DepositToAccountUseCase:
    def __init__(self, uow: IUnitOfWork):
        self.uow = uow

    async def execute(self, account_id: uuid.UUID, deposit_dto: DepositToAccountDTO) -> Account:
        async with self.uow:
            account = await self.uow.accounts.get_by_id(account_id)
            if not account:
                raise AccountNotFound()

            account.balance += deposit_dto.amount

            updated_account = await self.uow.accounts.update(account)
            await self.uow.commit()
            return updated_account
