import logging
import warnings

from pydantic_settings import BaseSettings

logger = logging.getLogger(__name__)

_SQLITE_DEFAULT = "sqlite:///:memory:"


class Settings(BaseSettings):
    database_url: str = _SQLITE_DEFAULT
    fine_rate_per_day: float = 0.50
    loan_period_days: int = 14

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}

    def __init__(self, **values):
        super().__init__(**values)
        if self.database_url == _SQLITE_DEFAULT:
            warnings.warn(
                "DATABASE_URL is not set — falling back to in-memory SQLite. "
                "Data will be lost on restart. Set DATABASE_URL in your .env file.",
                stacklevel=2,
            )


settings = Settings()
