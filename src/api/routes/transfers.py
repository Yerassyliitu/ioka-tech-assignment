import uuid
from fastapi import APIRouter, Depends, HTTPException
from dependency_injector.wiring import inject, Provide

from src.containers import Container
from src.application.uow import IUnitOfWork
from src.application.use_cases.create_transfer import CreateTransferUseCase, CreateTransferDTO
from src.application.use_cases.get_transaction import GetTransactionUseCase
from src.domain.entities.transaction import Transaction

router = APIRouter()

async def get_uow(uow: IUnitOfWork = Depends(Provide[Container.uow])) -> IUnitOfWork:
    return uow

@router.post("/", response_model=Transaction, status_code=201)
@inject
async def create_transfer(
    transfer_dto: CreateTransferDTO,
    use_case: CreateTransferUseCase = Depends(Provide[Container.create_transfer_use_case]),
):
    """
    Initiates a currency transfer between two accounts.
    """
    try:
        transaction = await use_case.execute(transfer_dto)
        return transaction
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="An unexpected error occurred.")


@router.get("/{transaction_id}", response_model=Transaction)
@inject
async def get_transaction(
    transaction_id: uuid.UUID,
    use_case: GetTransactionUseCase = Depends(Provide[Container.get_transaction_use_case]),
):
    """Retrieves a transaction by its ID."""
    try:
        transaction = await use_case.execute(transaction_id)
        return transaction
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
