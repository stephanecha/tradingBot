from abc import ABC, abstractmethod
from datetime import datetime
from pathlib import Path

import pandas as pd

from trading_bot.brokers.ig_markets import IGMarketsBroker
from trading_bot.domain.models import Candle


class HistoricalDataProvider(ABC):
    @abstractmethod
    def fetch_candles(self) -> list[Candle]: ...


class CsvDataProvider(HistoricalDataProvider):
    """Charge des bougies depuis un CSV (timestamp, open, high, low, close)."""

    def __init__(self, csv_path: str | Path) -> None:
        self._path = Path(csv_path)

    def fetch_candles(self) -> list[Candle]:
        df = pd.read_csv(self._path, parse_dates=["timestamp"])
        required = {"timestamp", "open", "high", "low", "close"}
        missing = required - set(df.columns)
        if missing:
            raise ValueError(f"Colonnes manquantes dans le CSV : {missing}")

        candles: list[Candle] = []
        for row in df.itertuples(index=False):
            candles.append(
                Candle(
                    timestamp=_to_datetime(row.timestamp),
                    open=float(row.open),
                    high=float(row.high),
                    low=float(row.low),
                    close=float(row.close),
                )
            )
        return candles


class IGHistoricalDataProvider(HistoricalDataProvider):
    """Récupère l'historique via l'API IG Markets."""

    def __init__(
        self,
        broker: IGMarketsBroker,
        epic: str,
        resolution: str,
        count: int,
    ) -> None:
        self._broker = broker
        self._epic = epic
        self._resolution = resolution
        self._count = count

    def fetch_candles(self) -> list[Candle]:
        self._broker.connect()
        try:
            return self._broker.fetch_candles(
                epic=self._epic,
                resolution=self._resolution,
                count=self._count,
            )
        finally:
            self._broker.disconnect()


def _to_datetime(value) -> datetime:
    if isinstance(value, datetime):
        return value
    return pd.Timestamp(value).to_pydatetime()
