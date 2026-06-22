from datetime import datetime, timedelta

from trading_bot.domain.models import Candle, Direction
from trading_bot.strategies.ma_crossover import MovingAverageCrossoverStrategy


def _make_candles(closes: list[float]) -> list[Candle]:
    base = datetime(2025, 1, 1)
    return [
        Candle(
            timestamp=base + timedelta(minutes=5 * i),
            open=c,
            high=c + 1,
            low=c - 1,
            close=c,
        )
        for i, c in enumerate(closes)
    ]


def test_long_signal_on_bullish_crossover() -> None:
    strategy = MovingAverageCrossoverStrategy(fast_period=3, slow_period=5)
    closes = [100.0] * 10 + [101, 102, 103, 104, 105, 106, 107, 108]
    signal = strategy.evaluate(_make_candles(closes))

    assert signal is not None
    assert signal.direction == Direction.LONG


def test_short_signal_on_bearish_crossover() -> None:
    strategy = MovingAverageCrossoverStrategy(fast_period=3, slow_period=5)
    closes = [110.0] * 10 + [109, 108, 107, 106, 105, 104, 103, 102]
    signal = strategy.evaluate(_make_candles(closes))

    assert signal is not None
    assert signal.direction == Direction.SHORT


def test_no_signal_without_crossover() -> None:
    strategy = MovingAverageCrossoverStrategy(fast_period=3, slow_period=5)
    closes = [100.0 + i * 0.1 for i in range(20)]
    signal = strategy.evaluate(_make_candles(closes))

    assert signal is None
