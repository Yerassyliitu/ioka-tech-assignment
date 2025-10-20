
import aio_pika
import json

from src.domain.entities.transaction import Transaction
from src.application.services.notifications import INotificationService
from .settings import MessagingSettings


class RabbitMQNotificationService(INotificationService):
    """A service that sends notifications using RabbitMQ."""

    def __init__(self, url: str):
        self._url = url
        self._exchange_name = "transaction_events"

    async def send_transaction_update(self, transaction: Transaction):
        """Connects to RabbitMQ, sends a message, and closes the connection."""
        try:
            connection = await aio_pika.connect_robust(self._url)
        except Exception as e:
            print(f"Error connecting to RabbitMQ: {e}")
            return

        async with connection:
            channel = await connection.channel()

            exchange = await channel.declare_exchange(
                self._exchange_name, aio_pika.ExchangeType.FANOUT
            )

            message_body = transaction.model_dump_json().encode()

            message = aio_pika.Message(
                body=message_body,
                content_type="application/json",
                delivery_mode=aio_pika.DeliveryMode.PERSISTENT, # Make message persistent
            )

            await exchange.publish(message, routing_key="") # routing_key is ignored for fanout

            print(f"[RabbitMQ] Sent message for transaction {transaction.id}")
