from pydantic_settings import BaseSettings

class BaseConfig(BaseSettings):
    class Config:
        case_sensitive = True
        env_file = ".env"


class Settings(BaseConfig):
    POSTGRES_URL: str = (
        "postgresql+asyncpg://user:password@127.0.0.1:5432/db-name"
    )

    # Email Configuration
    MAIL_USERNAME: str
    MAIL_PASSWORD: str
    MAIL_FROM: str
    MAIL_PORT: int = 587
    MAIL_SERVER: str = "smtp.gmail.com"
    MAIL_STARTTLS: bool = True
    MAIL_SSL_TLS: bool = False
    USE_CREDENTIALS: bool = True
    VALIDATE_CERTS: bool = True
    TEMPLATE_FOLDER: str = "mail/templates"

settings = Settings()