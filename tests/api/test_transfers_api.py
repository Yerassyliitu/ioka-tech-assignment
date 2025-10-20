
import pytest
import uuid
from fastapi.testclient import TestClient
from decimal import Decimal
from unittest.mock import patch


@pytest.mark.asyncio
async def test_full_transfer_workflow(client: TestClient):
    """An integration test that simulates the full workflow from creating accounts to making a transfer."""
    response_usd = client.post(
        "/accounts/",
        json={"user_id": "integration_user", "currency": "USD"}
    )
    assert response_usd.status_code == 201
    usd_account = response_usd.json()
    assert usd_account["currency"] == "USD"
    assert Decimal(usd_account["balance"]) == Decimal("0")
    usd_account_id = usd_account["id"]

    response_eur = client.post(
        "/accounts/",
        json={"user_id": "integration_user", "currency": "EUR"}
    )
    assert response_eur.status_code == 201
    eur_account = response_eur.json()
    eur_account_id = eur_account["id"]

    response_deposit = client.post(
        f"/accounts/{usd_account_id}/deposit",
        json={"amount": 1000}
    )
    assert response_deposit.status_code == 200
    assert Decimal(response_deposit.json()["balance"]) == Decimal("1000")

    response_transfer = client.post(
        "/transfers/",
        json={
            "source_account_id": usd_account_id,
            "destination_account_id": eur_account_id,
            "amount_sent": 100,
            "currency_sent": "USD",
            "currency_received": "EUR"
        }
    )
    assert response_transfer.status_code == 201
    transfer_details = response_transfer.json()

    assert transfer_details["status"] == "completed"
    assert Decimal(transfer_details["amount_sent"]) == Decimal("100")
    assert Decimal(transfer_details["amount_received"]) == Decimal("91.54") # (100 - 0.5% commission) * 0.92 rate
    assert Decimal(transfer_details["commission"]) == Decimal("0.50")

@pytest.mark.asyncio
@patch("aio_pika.connect_robust")
async def test_transfer_triggers_notification(mock_connect_robust, client: TestClient):
    """Tests that a successful transfer triggers a call to the messaging service."""
    response_usd = client.post("/accounts/", json={"user_id": "notification_user", "currency": "USD"})
    usd_account_id = response_usd.json()["id"]
    response_eur = client.post("/accounts/", json={"user_id": "notification_user", "currency": "EUR"})
    eur_account_id = response_eur.json()["id"]
    client.post(f"/accounts/{usd_account_id}/deposit", json={"amount": 200})

    response_transfer = client.post(
        "/transfers/",
        json={
            "source_account_id": usd_account_id,
            "destination_account_id": eur_account_id,
            "amount_sent": 100,
            "currency_sent": "USD",
            "currency_received": "EUR"
        }
    )

    assert response_transfer.status_code == 201
    mock_connect_robust.assert_called_once()


@pytest.mark.asyncio
async def test_get_transaction_by_id(client: TestClient):
    """Tests that a transaction can be retrieved by its ID."""
    response_usd = client.post("/accounts/", json={"user_id": "get_test_user", "currency": "USD"})
    usd_account_id = response_usd.json()["id"]
    response_eur = client.post("/accounts/", json={"user_id": "get_test_user", "currency": "EUR"})
    eur_account_id = response_eur.json()["id"]
    client.post(f"/accounts/{usd_account_id}/deposit", json={"amount": 200})
    response_transfer = client.post(
        "/transfers/",
        json={
            "source_account_id": usd_account_id,
            "destination_account_id": eur_account_id,
            "amount_sent": 150,
            "currency_sent": "USD",
            "currency_received": "EUR"
        }
    )
    transaction_id = response_transfer.json()["id"]

    response_get = client.get(f"/transfers/{transaction_id}")

    assert response_get.status_code == 200
    retrieved_transaction = response_get.json()
    assert retrieved_transaction["id"] == transaction_id
    assert Decimal(retrieved_transaction["amount_sent"]) == Decimal("150")


@pytest.mark.asyncio
async def test_get_transaction_not_found(client: TestClient):
    """Tests that a 404 is returned for a non-existent transaction ID."""
    non_existent_id = uuid.uuid4()

    response = client.get(f"/transfers/{non_existent_id}")

    assert response.status_code == 404
    error_data = response.json()
    assert error_data["code"] == "TRANSACTION_NOT_FOUND"
    assert error_data["detail_ru"] == "Транзакция не найдена."
