import uuid
from sqlalchemy import Column, String, Numeric, DateTime, Enum as SQLAlchemyEnum, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from src.domain.entities.transaction import TransactionStatus
from .session import Base

class AccountOrm(Base):
    __tablename__ = "accounts"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(String, nullable=False, index=True)
    currency = Column(String(3), nullable=False)
    balance = Column(Numeric(15, 2), nullable=False)

class TransactionOrm(Base):
    __tablename__ = "transactions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    source_account_id = Column(UUID(as_uuid=True), ForeignKey('accounts.id'), nullable=False, index=True)
    destination_account_id = Column(UUID(as_uuid=True), ForeignKey('accounts.id'), nullable=False, index=True)

    amount_sent = Column(Numeric(15, 2), nullable=False)
    currency_sent = Column(String(3), nullable=False)

    amount_received = Column(Numeric(15, 2), nullable=False)
    currency_received = Column(String(3), nullable=False)

    exchange_rate = Column(Numeric(15, 6), nullable=False)
    commission = Column(Numeric(15, 2), nullable=False)

    status = Column(SQLAlchemyEnum(TransactionStatus), nullable=False, default=TransactionStatus.CREATED)
    created_at = Column(DateTime, nullable=False)
    updated_at = Column(DateTime, nullable=False)

    source_account = relationship("AccountOrm", foreign_keys=[source_account_id])
    destination_account = relationship("AccountOrm", foreign_keys=[destination_account_id])
