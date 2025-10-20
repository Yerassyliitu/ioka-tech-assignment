
import pytest
from unittest.mock import AsyncMock, ANY

from src.application.use_cases.create_account import CreateAccountUseCase, CreateAccountDTO
from src.domain.entities.account import Account


@pytest.mark.asyncio
async def test_create_account_success():
    """Tests that an account is created successfully."""
    mock_uow = AsyncMock()
    mock_uow.accounts.create.side_effect = lambda account: account

    use_case = CreateAccountUseCase(uow=mock_uow)
    account_dto = CreateAccountDTO(user_id="test_user", currency="USD")

    created_account = await use_case.execute(account_dto)

    mock_uow.accounts.create.assert_called_once_with(ANY)
    mock_uow.commit.assert_called_once()

    assert isinstance(created_account, Account)
    assert created_account.user_id == "test_user"
    assert created_account.currency == "USD"
    assert created_account.user_id == "test_user"
    assert created_account.currency == "USD"
