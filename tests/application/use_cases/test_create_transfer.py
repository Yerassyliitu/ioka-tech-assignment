import pytest
import uuid
from decimal import Decimal
from unittest.mock import AsyncMock

from src.application.use_cases.create_transfer import CreateTransferUseCase, CreateTransferDTO
from src.domain.entities.account import Account
from src.domain.entities.transaction import TransactionStatus
from src.application.services.currency_converter import MockCurrencyConverter
from src.application.services.notifications import INotificationService
from src.application.exceptions import (
    AccountNotFound,
    InsufficientFunds,
    SameAccountTransfer,
    CurrencyMismatch,
)

@pytest.fixture
def create_transfer_use_case(test_uow: IUnitOfWork, notification_service: INotificationService):
    """Fixture to provide a CreateTransferUseCase with a test UoW and notification service."""
    currency_converter = MockCurrencyConverter()
    return CreateTransferUseCase(test_uow, currency_converter, notification_service)

@pytest.mark.asyncio
async def test_create_transfer_success(create_transfer_use_case: CreateTransferUseCase, notification_service: INotificationService):
    """Test a successful transfer between two accounts."""
    notification_service.send_transaction_update = AsyncMock()

    async with create_transfer_use_case.uow as uow:
        source_account = Account(user_id="user1", currency="USD", balance=Decimal("1000"))
        dest_account = Account(user_id="user2", currency="EUR", balance=Decimal("500"))
        await uow.accounts.create(source_account)
        await uow.accounts.create(dest_account)
        await uow.commit()

    transfer_dto = CreateTransferDTO(
        source_account_id=source_account.id,
        destination_account_id=dest_account.id,
        amount_sent=Decimal("100"),
        currency_sent="USD",
        currency_received="EUR",
    )

    transaction = await create_transfer_use_case.execute(transfer_dto)

    assert transaction.status == TransactionStatus.COMPLETED
    assert transaction.amount_sent == Decimal("100")
    assert transaction.commission == Decimal("0.50")
    assert transaction.amount_received == Decimal("91.54")

    async with create_transfer_use_case.uow as uow:
        updated_source_account = await uow.accounts.get_by_id(source_account.id)
        updated_dest_account = await uow.accounts.get_by_id(dest_account.id)

    assert updated_source_account.balance == Decimal("900")
    assert updated_dest_account.balance == Decimal("591.54")

    notification_service.send_transaction_update.assert_called_once_with(transaction)

@pytest.mark.asyncio
async def test_create_transfer_insufficient_funds(create_transfer_use_case: CreateTransferUseCase):
    """Test that a transfer fails if the source account has insufficient funds."""
    async with create_transfer_use_case.uow as uow:
        source_account = Account(user_id="user1", currency="USD", balance=Decimal("50"))
        dest_account = Account(user_id="user2", currency="EUR", balance=Decimal("500"))
        await uow.accounts.create(source_account)
        await uow.accounts.create(dest_account)
        await uow.commit()

    transfer_dto = CreateTransferDTO(
        source_account_id=source_account.id,
        destination_account_id=dest_account.id,
        amount_sent=Decimal("100"),
        currency_sent="USD",
        currency_received="EUR",
    )

    with pytest.raises(InsufficientFunds):
        await create_transfer_use_case.execute(transfer_dto)

@pytest.mark.asyncio
async def test_create_transfer_same_account(create_transfer_use_case: CreateTransferUseCase):
    """Test that a transfer fails if the source and destination accounts are the same."""
    account_id = uuid.uuid4()
    transfer_dto = CreateTransferDTO(
        source_account_id=account_id,
        destination_account_id=account_id,
        amount_sent=Decimal("100"),
        currency_sent="USD",
        currency_received="EUR",
    )

    with pytest.raises(SameAccountTransfer):
        await create_transfer_use_case.execute(transfer_dto)

@pytest.mark.asyncio
async def test_create_transfer_source_account_not_found(create_transfer_use_case: CreateTransferUseCase):
    """Test that a transfer fails if the source account is not found."""
    async with create_transfer_use_case.uow as uow:
        dest_account = Account(user_id="user2", currency="EUR", balance=Decimal("500"))
        await uow.accounts.create(dest_account)
        await uow.commit()

    transfer_dto = CreateTransferDTO(
        source_account_id=uuid.uuid4(),
        destination_account_id=dest_account.id,
        amount_sent=Decimal("100"),
        currency_sent="USD",
        currency_received="EUR",
    )

    with pytest.raises(AccountNotFound):
        await create_transfer_use_case.execute(transfer_dto)

@pytest.mark.asyncio
async def test_create_transfer_destination_account_not_found(create_transfer_use_case: CreateTransferUseCase):
    """Test that a transfer fails if the destination account is not found."""
    async with create_transfer_use_case.uow as uow:
        source_account = Account(user_id="user1", currency="USD", balance=Decimal("1000"))
        await uow.accounts.create(source_account)
        await uow.commit()

    transfer_dto = CreateTransferDTO(
        source_account_id=source_account.id,
        destination_account_id=uuid.uuid4(),
        amount_sent=Decimal("100"),
        currency_sent="USD",
        currency_received="EUR",
    )

    with pytest.raises(AccountNotFound):
        await create_transfer_use_case.execute(transfer_dto)

@pytest.mark.asyncio
async def test_create_transfer_currency_mismatch(create_transfer_use_case: CreateTransferUseCase):
    """Test that a transfer fails if the currency does not match the account."""
    async with create_transfer_use_case.uow as uow:
        source_account = Account(user_id="user1", currency="USD", balance=Decimal("1000"))
        dest_account = Account(user_id="user2", currency="EUR", balance=Decimal("500"))
        await uow.accounts.create(source_account)
        await uow.accounts.create(dest_account)
        await uow.commit()

    transfer_dto = CreateTransferDTO(
        source_account_id=source_account.id,
        destination_account_id=dest_account.id,
        amount_sent=Decimal("100"),
        currency_sent="GBP",
        currency_received="EUR",
    )

    with pytest.raises(CurrencyMismatch):
        await create_transfer_use_case.execute(transfer_dto)
