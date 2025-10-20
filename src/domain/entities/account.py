import uuid
from decimal import Decimal
from pydantic import BaseModel, Field

class Account(BaseModel):
    """Represents a user's account in a specific currency."""
    id: uuid.UUID = Field(default_factory=uuid.uuid4)
    user_id: str # In a real system, this would likely be a UUID linking to a User entity
    currency: str = Field(..., min_length=3, max_length=3, description="ISO 4217 currency code, e.g., 'USD'")
    balance: Decimal = Field(default=Decimal('0.0'), ge=0, description="The current balance of the account.")

    model_config = {"from_attributes": True}
