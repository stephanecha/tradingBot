from dataclasses import dataclass

from trading_bot.domain.models import Candle, Direction, Signal
from trading_bot.indicators.moving_average import simple_moving_average


@dataclass
class MovingAverageCrossoverStrategy:
    """
    Signal long  : MM rapide croise la MM lente à la hausse.
    Signal short : MM rapide croise la MM lente à la baisse.
    """

    fast_period: int = 60
    slow_period: int = 240
    name: str = "ma_crossover"

    def __post_init__(self) -> None:
        if self.fast_period >= self.slow_period:
            raise ValueError("fast_period must be strictly less than slow_period")

    @property
    def warmup_bars(self) -> int:
        return self.slow_period + 1

    def evaluate(self, candles: list[Candle]) -> Signal | None:
        if len(candles) < self.slow_period + 1:
            return None

        closes = [c.close for c in candles]
        fast_ma = simple_moving_average(closes, self.fast_period)
        slow_ma = simple_moving_average(closes, self.slow_period)

        prev_fast, curr_fast = fast_ma[-2], fast_ma[-1]
        prev_slow, curr_slow = slow_ma[-2], slow_ma[-1]

        if None in (prev_fast, curr_fast, prev_slow, curr_slow):
            return None

        candle = candles[-1]

        if prev_fast <= prev_slow and curr_fast > curr_slow:
            return Signal(
                direction=Direction.LONG,
                reason=f"MM{self.fast_period} croise MM{self.slow_period} à la hausse",
                fast_ma=curr_fast,
                slow_ma=curr_slow,
                price=candle.close,
                timestamp=candle.timestamp,
            )

        if prev_fast >= prev_slow and curr_fast < curr_slow:
            return Signal(
                direction=Direction.SHORT,
                reason=f"MM{self.fast_period} croise MM{self.slow_period} à la baisse",
                fast_ma=curr_fast,
                slow_ma=curr_slow,
                price=candle.close,
                timestamp=candle.timestamp,
            )

        return None
