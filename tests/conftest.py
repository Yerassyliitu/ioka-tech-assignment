import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from dependency_injector import providers

from src.main import create_app
from src.containers import Container
from src.infrastructure.database.session import Base
from src.infrastructure.database.uow import SqlAlchemyUnitOfWork
from src.application.services.currency_converter import MockCurrencyConverter
from src.application.services.notifications import LoggingNotificationService

TEST_DATABASE_URL = "sqlite:///:memory:"

@pytest.fixture(scope="session")
def db_engine():
    """Fixture for creating a test database engine."""
    engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    yield engine
    Base.metadata.drop_all(bind=engine)

@pytest.fixture(scope="function")
def db_session(db_engine):
    """Fixture for creating a test database session."""
    connection = db_engine.connect()
    Session = sessionmaker(autocommit=False, autoflush=False, bind=connection)
    session = Session()
    yield session
    session.close()
    connection.close()

@pytest.fixture(scope="function")
def test_uow(db_session):
    """Fixture for a test Unit of Work."""
    return SqlAlchemyUnitOfWork(session_factory=lambda: db_session)

@pytest.fixture(scope="function")
def notification_service():
    """Fixture for a mock notification service."""
    return LoggingNotificationService()

@pytest.fixture(scope="function")
def test_container(test_uow, notification_service):
    """Fixture for a test DI container."""
    container = Container()
    container.uow.override(providers.Factory(lambda: test_uow))
    container.currency_converter.override(providers.Factory(MockCurrencyConverter))
    container.notification_service.override(providers.Factory(lambda: notification_service))
    yield container
    container.unwire()

@pytest.fixture(scope="function")
def test_app(test_container):
    """Fixture for the FastAPI test application."""
    app = create_app()
    app.container = test_container
    return app

@pytest.fixture(scope="function")
def client(test_app):
    """Fixture for the FastAPI test client."""
    with TestClient(test_app) as c:
        yield c
