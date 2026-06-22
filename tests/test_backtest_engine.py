from datetime import datetime, timedelta

from trading_bot.backtest.engine import BacktestEngine
from trading_bot.backtest.models import ExitReason
from trading_bot.domain.models import Candle, Direction
from trading_bot.strategies.ma_crossover import MovingAverageCrossoverStrategy


def _candles_from_closes(closes: list[float]) -> list[Candle]:
    base = datetime(2025, 1, 1)
    return [
        Candle(
            timestamp=base + timedelta(minutes=5 * i),
            open=c,
            high=c + 5,
            low=c - 5,
            close=c,
        )
        for i, c in enumerate(closes)
    ]


def test_long_trade_hits_take_profit() -> None:
    strategy = MovingAverageCrossoverStrategy(fast_period=3, slow_period=5)
    closes = [100.0] * 10 + [101, 102, 103, 104, 105, 106, 107, 108, 115]
    candles = _candles_from_closes(closes)

    engine = BacktestEngine(
        strategy=strategy,
        take_profit_points=10.0,
        stop_loss_points=10.0,
    )
    result = engine.run(candles)

    assert result.total_trades >= 1
    tp_trades = [t for t in result.trades if t.exit_reason == ExitReason.TAKE_PROFIT]
    assert tp_trades
    assert tp_trades[0].direction == Direction.LONG
    assert tp_trades[0].pnl_points == 10.0


def test_short_trade_hits_stop_loss() -> None:
    strategy = MovingAverageCrossoverStrategy(fast_period=3, slow_period=5)
    closes = [110.0] * 10 + [109, 108, 107, 106, 105, 104, 103, 115]
    candles = _candles_from_closes(closes)

    engine = BacktestEngine(
        strategy=strategy,
        take_profit_points=10.0,
        stop_loss_points=10.0,
    )
    result = engine.run(candles)

    short_trades = [t for t in result.trades if t.direction == Direction.SHORT]
    assert short_trades
    sl_trades = [t for t in short_trades if t.exit_reason == ExitReason.STOP_LOSS]
    assert sl_trades
    assert sl_trades[0].pnl_points == -10.0
