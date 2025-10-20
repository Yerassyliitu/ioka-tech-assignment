import uuid
from decimal import Decimal
from pydantic import BaseModel, Field

from src.domain.entities.transaction import Transaction, TransactionStatus
from src.application.uow import IUnitOfWork
from src.application.services.currency_converter import ICurrencyConverter
from src.application.services.notifications import INotificationService
from src.application.exceptions import (
    AccountNotFound,
    InsufficientFunds,
    SameAccountTransfer,
    CurrencyMismatch,
)


class CreateTransferDTO(BaseModel):
    """Data Transfer Object for creating a transfer."""
    source_account_id: uuid.UUID
    destination_account_id: uuid.UUID
    amount_sent: Decimal = Field(..., gt=0)
    currency_sent: str
    currency_received: str


class CreateTransferUseCase:
    def __init__(
        self, 
        uow: IUnitOfWork,
        currency_converter: ICurrencyConverter,
        notification_service: INotificationService
    ):
        self.uow = uow
        self.currency_converter = currency_converter
        self.notification_service = notification_service

    async def execute(self, transfer_dto: CreateTransferDTO) -> Transaction:
        async with self.uow:
            if transfer_dto.source_account_id == transfer_dto.destination_account_id:
                raise SameAccountTransfer()

            source_account = await self.uow.accounts.get_by_id_for_update(transfer_dto.source_account_id)
            if not source_account:
                raise AccountNotFound()

            dest_account = await self.uow.accounts.get_by_id_for_update(transfer_dto.destination_account_id)
            if not dest_account:
                raise AccountNotFound()

            if source_account.currency != transfer_dto.currency_sent:
                raise CurrencyMismatch()
            
            if dest_account.currency != transfer_dto.currency_received:
                raise CurrencyMismatch()

            if source_account.balance < transfer_dto.amount_sent:
                raise InsufficientFunds()

            exchange_rate = await self.currency_converter.get_exchange_rate(
                from_currency=transfer_dto.currency_sent,
                to_currency=transfer_dto.currency_received
            )

            commission = transfer_dto.amount_sent * Decimal("0.005")
            amount_to_convert = transfer_dto.amount_sent - commission
            amount_received = amount_to_convert * exchange_rate

            source_account.balance -= transfer_dto.amount_sent
            dest_account.balance += amount_received

            await self.uow.accounts.update(source_account)
            await self.uow.accounts.update(dest_account)

            transaction = Transaction(
                source_account_id=source_account.id,
                destination_account_id=dest_account.id,
                amount_sent=transfer_dto.amount_sent,
                currency_sent=transfer_dto.currency_sent,
                amount_received=amount_received.quantize(Decimal('0.01')),
                currency_received=transfer_dto.currency_received,
                exchange_rate=exchange_rate,
                commission=commission.quantize(Decimal('0.01')),
                status=TransactionStatus.COMPLETED
            )

            created_transaction = await self.uow.transactions.create(transaction)
            await self.uow.commit()

            await self.notification_service.send_transaction_update(created_transaction)

            return created_transaction
