import uuid
from datetime import datetime, timezone
from decimal import Decimal
from enum import Enum
from pydantic import BaseModel, Field

class TransactionStatus(str, Enum):
    """Enum for the status of a transaction."""
    CREATED = "created"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"

class Transaction(BaseModel):
    """Represents a currency exchange transaction between two accounts."""
    id: uuid.UUID = Field(default_factory=uuid.uuid4)
    source_account_id: uuid.UUID
    destination_account_id: uuid.UUID

    amount_sent: Decimal = Field(..., gt=0, description="The amount of currency debited from the source account.")
    currency_sent: str = Field(..., min_length=3, max_length=3, description="ISO 4217 code of the sent currency.")

    amount_received: Decimal = Field(..., gt=0, description="The amount of currency credited to the destination account.")
    currency_received: str = Field(..., min_length=3, max_length=3, description="ISO 4217 code of the received currency.")

    exchange_rate: Decimal = Field(..., gt=0, description="The exchange rate applied during the transaction.")
    commission: Decimal = Field(..., ge=0, description="The commission fee charged for the transaction.")

    status: TransactionStatus = Field(default=TransactionStatus.CREATED)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    model_config = {"from_attributes": True}
