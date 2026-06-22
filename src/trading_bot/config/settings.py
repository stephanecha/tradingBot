from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # IG Markets
    ig_username: str = Field(..., alias="IG_USERNAME")
    ig_password: str = Field(..., alias="IG_PASSWORD")
    ig_api_key: str = Field(..., alias="IG_API_KEY")
    ig_account_type: Literal["DEMO", "LIVE"] = Field("DEMO", alias="IG_ACCOUNT_TYPE")
    ig_account_number: str | None = Field(None, alias="IG_ACCOUNT_NUMBER")
    ig_session_version: str = Field("3", alias="IG_SESSION_VERSION")

    # Instrument
    epic: str = Field("IX.D.DAX.DAILY.IP", alias="EPIC")
    currency_code: str = Field("EUR", alias="CURRENCY_CODE")
    position_size: float = Field(1.0, alias="POSITION_SIZE", gt=0)

    # Timeframe & indicateurs
    resolution: str = Field("5Min", alias="RESOLUTION")
    candle_count: int = Field(300, alias="CANDLE_COUNT", ge=50)
    fast_ma_period: int = Field(60, alias="FAST_MA_PERIOD", ge=2)
    slow_ma_period: int = Field(240, alias="SLOW_MA_PERIOD", ge=2)

    # Risk
    take_profit_points: float = Field(10.0, alias="TAKE_PROFIT_POINTS", gt=0)
    stop_loss_points: float = Field(10.0, alias="STOP_LOSS_POINTS", gt=0)

    # Engine
    poll_interval_seconds: int = Field(60, alias="POLL_INTERVAL_SECONDS", ge=5)


@lru_cache
def get_settings() -> Settings:
    return Settings()
