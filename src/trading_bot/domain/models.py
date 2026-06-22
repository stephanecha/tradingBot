from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class Direction(str, Enum):
    LONG = "BUY"
    SHORT = "SELL"

    @property
    def opposite(self) -> "Direction":
        return Direction.SHORT if self == Direction.LONG else Direction.LONG


@dataclass(frozen=True)
class Candle:
    timestamp: datetime
    open: float
    high: float
    low: float
    close: float


@dataclass(frozen=True)
class Signal:
    direction: Direction
    reason: str
    fast_ma: float
    slow_ma: float
    price: float
    timestamp: datetime


@dataclass
class Position:
    deal_id: str
    epic: str
    direction: Direction
    size: float
    open_level: float
    stop_level: float | None = None
    limit_level: float | None = None


@dataclass
class OrderRequest:
    epic: str
    direction: Direction
    size: float
    stop_loss_points: float
    take_profit_points: float
    currency_code: str = "EUR"
    metadata: dict = field(default_factory=dict)
