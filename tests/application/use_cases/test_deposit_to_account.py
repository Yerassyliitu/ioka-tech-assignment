
import pytest
import uuid
from decimal import Decimal
from unittest.mock import AsyncMock

from src.application.use_cases.deposit_to_account import DepositToAccountUseCase, DepositToAccountDTO
from src.domain.entities.account import Account
from src.application.exceptions import AccountNotFound


@pytest.mark.asyncio
async def test_deposit_to_account_success():
    """Tests that a deposit is made successfully."""
    mock_uow = AsyncMock()
    account_id = uuid.uuid4()
    existing_account = Account(id=account_id, user_id="test_user", currency="USD", balance=Decimal("100"))
    mock_uow.accounts.get_by_id.return_value = existing_account
    mock_uow.accounts.update.side_effect = lambda account: account

    use_case = DepositToAccountUseCase(uow=mock_uow)
    deposit_dto = DepositToAccountDTO(amount=Decimal("50"))

    updated_account = await use_case.execute(account_id, deposit_dto)

    mock_uow.accounts.get_by_id.assert_called_once_with(account_id)
    mock_uow.accounts.update.assert_called_once_with(existing_account)
    mock_uow.commit.assert_called_once()

    assert updated_account.balance == Decimal("150")


@pytest.mark.asyncio
async def test_deposit_to_account_not_found():
    """Tests that a ValueError is raised when the account is not found."""
    mock_uow = AsyncMock()
    account_id = uuid.uuid4()
    mock_uow.accounts.get_by_id.return_value = None

    use_case = DepositToAccountUseCase(uow=mock_uow)
    deposit_dto = DepositToAccountDTO(amount=Decimal("50"))

    with pytest.raises(AccountNotFound):
        await use_case.execute(account_id, deposit_dto)

    mock_uow.commit.assert_not_called()

