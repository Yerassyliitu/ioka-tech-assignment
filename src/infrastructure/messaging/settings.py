
from pydantic_settings import BaseSettings

class MessagingSettings(BaseSettings):
    """Messaging configuration settings."""
    url: str = "amqp://user:password@localhost/"

messaging_settings = MessagingSettings()
