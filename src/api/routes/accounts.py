import uuid
from fastapi import APIRouter, Depends, HTTPException
from dependency_injector.wiring import inject, Provide

from src.containers import Container
from src.application.use_cases.create_account import CreateAccountUseCase, CreateAccountDTO
from src.application.use_cases.deposit_to_account import DepositToAccountUseCase, DepositToAccountDTO
from src.domain.entities.account import Account
from src.api.routes.transfers import get_uow

router = APIRouter()

@router.post("/", response_model=Account, status_code=201)
@inject
async def create_account(
    account_dto: CreateAccountDTO,
    use_case: CreateAccountUseCase = Depends(Provide[Container.create_account_use_case]),
):
    """
    Creates a new user account in a specific currency.
    """
    return await use_case.execute(account_dto)

@router.post("/{account_id}/deposit", response_model=Account)
@inject
async def deposit_to_account(
    account_id: uuid.UUID,
    deposit_dto: DepositToAccountDTO,
    use_case: DepositToAccountUseCase = Depends(Provide[Container.deposit_to_account_use_case]),
):
    """
    Deposits a certain amount to a specific account.
    """
    return await use_case.execute(account_id, deposit_dto)
