from abc import ABC, abstractmethod
from typing import Protocol, runtime_checkable

from trading_bot.domain.models import Candle, OrderRequest, Position, Signal


@runtime_checkable
class Strategy(Protocol):
    """Contrat pour toute stratégie de trading."""

    @property
    def name(self) -> str: ...

    @property
    def warmup_bars(self) -> int: ...

    def evaluate(self, candles: list[Candle]) -> Signal | None: ...


class Broker(ABC):
    """Contrat pour tout connecteur broker."""

    @abstractmethod
    def connect(self) -> None: ...

    @abstractmethod
    def disconnect(self) -> None: ...

    @abstractmethod
    def fetch_candles(self, epic: str, resolution: str, count: int) -> list[Candle]: ...

    @abstractmethod
    def get_open_positions(self, epic: str | None = None) -> list[Position]: ...

    @abstractmethod
    def open_position(self, request: OrderRequest) -> Position: ...

    @abstractmethod
    def close_position(self, position: Position) -> None: ...
