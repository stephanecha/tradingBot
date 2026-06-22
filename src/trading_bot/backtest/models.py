from dataclasses import dataclass
from datetime import datetime
from enum import Enum

from trading_bot.domain.models import Direction


class ExitReason(str, Enum):
    TAKE_PROFIT = "take_profit"
    STOP_LOSS = "stop_loss"
    SIGNAL_REVERSE = "signal_reverse"
    END_OF_DATA = "end_of_data"


@dataclass(frozen=True)
class BacktestTrade:
    direction: Direction
    entry_time: datetime
    exit_time: datetime
    entry_price: float
    exit_price: float
    size: float
    pnl_points: float
    exit_reason: ExitReason

    @property
    def pnl(self) -> float:
        return self.pnl_points * self.size

    @property
    def is_winner(self) -> bool:
        return self.pnl_points > 0


@dataclass
class BacktestResult:
    trades: list[BacktestTrade]
    initial_capital: float
    final_capital: float

    @property
    def total_trades(self) -> int:
        return len(self.trades)

    @property
    def winning_trades(self) -> int:
        return sum(1 for t in self.trades if t.is_winner)

    @property
    def losing_trades(self) -> int:
        return sum(1 for t in self.trades if t.pnl_points < 0)

    @property
    def win_rate(self) -> float:
        if not self.trades:
            return 0.0
        return self.winning_trades / len(self.trades) * 100

    @property
    def total_pnl(self) -> float:
        return self.final_capital - self.initial_capital

    @property
    def total_pnl_points(self) -> float:
        return sum(t.pnl_points for t in self.trades)

    @property
    def profit_factor(self) -> float | None:
        gross_profit = sum(t.pnl for t in self.trades if t.pnl > 0)
        gross_loss = abs(sum(t.pnl for t in self.trades if t.pnl < 0))
        if gross_loss == 0:
            return None
        return gross_profit / gross_loss

    @property
    def max_drawdown(self) -> float:
        if not self.trades:
            return 0.0
        equity = self.initial_capital
        peak = equity
        max_dd = 0.0
        for trade in self.trades:
            equity += trade.pnl
            peak = max(peak, equity)
            max_dd = max(max_dd, peak - equity)
        return max_dd
