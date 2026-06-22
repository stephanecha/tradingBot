from dataclasses import dataclass
from datetime import datetime

from trading_bot.backtest.models import BacktestResult, BacktestTrade, ExitReason
from trading_bot.domain.interfaces import Strategy
from trading_bot.domain.models import Candle, Direction, Signal


@dataclass
class _OpenTrade:
    direction: Direction
    entry_time: datetime
    entry_price: float
    take_profit: float
    stop_loss: float
    size: float


@dataclass
class BacktestEngine:
    strategy: Strategy
    take_profit_points: float
    stop_loss_points: float
    position_size: float = 1.0
    initial_capital: float = 10000.0
    close_on_reverse_signal: bool = True

    def run(self, candles: list[Candle]) -> BacktestResult:
        if len(candles) < self.strategy.warmup_bars:
            raise ValueError(
                f"Pas assez de bougies ({len(candles)}), "
                f"minimum requis : {self.strategy.warmup_bars}"
            )

        trades: list[BacktestTrade] = []
        open_trade: _OpenTrade | None = None
        start_index = self.strategy.warmup_bars

        for i in range(start_index, len(candles)):
            window = candles[: i + 1]
            candle = candles[i]

            if open_trade is not None:
                exit_info = self._check_tp_sl(open_trade, candle)
                if exit_info is not None:
                    trades.append(
                        self._close_trade(open_trade, candle.timestamp, *exit_info)
                    )
                    open_trade = None

            if open_trade is not None and self.close_on_reverse_signal:
                signal = self.strategy.evaluate(window)
                if signal and signal.direction != open_trade.direction:
                    trades.append(
                        self._close_trade(
                            open_trade,
                            candle.timestamp,
                            candle.close,
                            ExitReason.SIGNAL_REVERSE,
                        )
                    )
                    open_trade = None

            if open_trade is None:
                signal = self.strategy.evaluate(window)
                if signal:
                    open_trade = self._open_trade(signal)

        if open_trade is not None:
            last = candles[-1]
            trades.append(
                self._close_trade(
                    open_trade,
                    last.timestamp,
                    last.close,
                    ExitReason.END_OF_DATA,
                )
            )

        final_capital = self.initial_capital + sum(t.pnl for t in trades)
        return BacktestResult(
            trades=trades,
            initial_capital=self.initial_capital,
            final_capital=final_capital,
        )

    def _open_trade(self, signal: Signal) -> _OpenTrade:
        if signal.direction == Direction.LONG:
            return _OpenTrade(
                direction=Direction.LONG,
                entry_time=signal.timestamp,
                entry_price=signal.price,
                take_profit=signal.price + self.take_profit_points,
                stop_loss=signal.price - self.stop_loss_points,
                size=self.position_size,
            )
        return _OpenTrade(
            direction=Direction.SHORT,
            entry_time=signal.timestamp,
            entry_price=signal.price,
            take_profit=signal.price - self.take_profit_points,
            stop_loss=signal.price + self.stop_loss_points,
            size=self.position_size,
        )

    def _check_tp_sl(
        self, trade: _OpenTrade, candle: Candle
    ) -> tuple[float, ExitReason] | None:
        if trade.direction == Direction.LONG:
            sl_hit = candle.low <= trade.stop_loss
            tp_hit = candle.high >= trade.take_profit
            if sl_hit and tp_hit:
                return trade.stop_loss, ExitReason.STOP_LOSS
            if sl_hit:
                return trade.stop_loss, ExitReason.STOP_LOSS
            if tp_hit:
                return trade.take_profit, ExitReason.TAKE_PROFIT
        else:
            sl_hit = candle.high >= trade.stop_loss
            tp_hit = candle.low <= trade.take_profit
            if sl_hit and tp_hit:
                return trade.stop_loss, ExitReason.STOP_LOSS
            if sl_hit:
                return trade.stop_loss, ExitReason.STOP_LOSS
            if tp_hit:
                return trade.take_profit, ExitReason.TAKE_PROFIT
        return None

    @staticmethod
    def _close_trade(
        trade: _OpenTrade,
        exit_time: datetime,
        exit_price: float,
        reason: ExitReason,
    ) -> BacktestTrade:
        if trade.direction == Direction.LONG:
            pnl_points = exit_price - trade.entry_price
        else:
            pnl_points = trade.entry_price - exit_price

        return BacktestTrade(
            direction=trade.direction,
            entry_time=trade.entry_time,
            exit_time=exit_time,
            entry_price=trade.entry_price,
            exit_price=exit_price,
            size=trade.size,
            pnl_points=pnl_points,
            exit_reason=reason,
        )
