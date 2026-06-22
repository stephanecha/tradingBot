from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class BacktestSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # IG (optionnel — requis seulement pour --source ig)
    ig_username: str | None = Field(None, alias="IG_USERNAME")
    ig_password: str | None = Field(None, alias="IG_PASSWORD")
    ig_api_key: str | None = Field(None, alias="IG_API_KEY")
    ig_account_type: str = Field("DEMO", alias="IG_ACCOUNT_TYPE")
    ig_account_number: str | None = Field(None, alias="IG_ACCOUNT_NUMBER")
    ig_session_version: str = Field("3", alias="IG_SESSION_VERSION")

    epic: str = Field("IX.D.DAX.DAILY.IP", alias="EPIC")
    resolution: str = Field("5Min", alias="RESOLUTION")
    position_size: float = Field(1.0, alias="POSITION_SIZE", gt=0)

    fast_ma_period: int = Field(60, alias="FAST_MA_PERIOD", ge=2)
    slow_ma_period: int = Field(240, alias="SLOW_MA_PERIOD", ge=2)
    take_profit_points: float = Field(10.0, alias="TAKE_PROFIT_POINTS", gt=0)
    stop_loss_points: float = Field(10.0, alias="STOP_LOSS_POINTS", gt=0)

    backtest_candle_count: int = Field(2000, alias="BACKTEST_CANDLE_COUNT", ge=100)
    backtest_initial_capital: float = Field(
        10000.0, alias="BACKTEST_INITIAL_CAPITAL", gt=0
    )
