from dependency_injector import containers, providers
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from src.infrastructure.database.settings import settings
from src.infrastructure.messaging.settings import messaging_settings
from src.infrastructure.database.uow import SqlAlchemyUnitOfWork
from src.application.services.currency_converter import MockCurrencyConverter
from src.application.services.notifications import INotificationService
from src.infrastructure.messaging.rabbitmq import RabbitMQNotificationService
from src.application.use_cases.create_transfer import CreateTransferUseCase
from src.application.use_cases.get_transaction import GetTransactionUseCase
from src.application.use_cases.create_account import CreateAccountUseCase
from src.application.use_cases.deposit_to_account import DepositToAccountUseCase


class Container(containers.DeclarativeContainer):

    wiring_config = containers.WiringConfiguration(
        modules=[
            ".api.routes.transfers", 
            ".api.routes.accounts",
            ".application.uow",
            ".infrastructure.messaging.rabbitmq"
        ]
    )

    # Config
    db_config = providers.Configuration()
    db_config.from_pydantic(settings)

    messaging_config = providers.Configuration()
    messaging_config.from_pydantic(messaging_settings)

    # Database
    db_engine = providers.Singleton(create_engine, url=db_config.url)

    db_session_factory = providers.Factory(
        sessionmaker,
        bind=db_engine,
        autocommit=False,
        autoflush=False,
    )

    # Unit of Work
    uow = providers.Factory(
        SqlAlchemyUnitOfWork,
        session_factory=db_session_factory,
    )

    # Services
    currency_converter = providers.Factory(MockCurrencyConverter)
    notification_service = providers.Factory(
        RabbitMQNotificationService,
        url=messaging_config.url,
    )

    # Use Cases
    create_account_use_case = providers.Factory(
        CreateAccountUseCase,
        uow=uow,
    )

    create_transfer_use_case = providers.Factory(
        CreateTransferUseCase,
        uow=uow,
        currency_converter=currency_converter,
        notification_service=notification_service,
    )

    get_transaction_use_case = providers.Factory(
        GetTransactionUseCase,
        uow=uow,
    )

    deposit_to_account_use_case = providers.Factory(
        DepositToAccountUseCase,
        uow=uow,
    )

