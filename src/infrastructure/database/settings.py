from pydantic_settings import BaseSettings

class DatabaseSettings(BaseSettings):
    """Database configuration settings."""
    url: str = "postgresql+psycopg2://user:password@localhost/currency_exchange"

settings = DatabaseSettings()
