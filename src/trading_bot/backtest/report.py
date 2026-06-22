from trading_bot.backtest.models import BacktestResult, BacktestTrade


def format_backtest_report(result: BacktestResult) -> str:
    lines = [
        "=" * 50,
        "RAPPORT DE BACKTEST",
        "=" * 50,
        f"Trades totaux     : {result.total_trades}",
        f"Gagnants          : {result.winning_trades}",
        f"Perdants          : {result.losing_trades}",
        f"Taux de réussite  : {result.win_rate:.1f} %",
        f"PnL total (pts)   : {result.total_pnl_points:+.2f}",
        f"PnL total         : {result.total_pnl:+.2f}",
        f"Capital initial   : {result.initial_capital:.2f}",
        f"Capital final     : {result.final_capital:.2f}",
        f"Drawdown max      : {result.max_drawdown:.2f}",
    ]

    pf = result.profit_factor
    if pf is not None:
        lines.append(f"Profit factor     : {pf:.2f}")
    else:
        lines.append("Profit factor     : N/A (aucune perte)")

    if result.trades:
        lines.extend(["", "Derniers trades :", "-" * 50])
        for trade in result.trades[-10:]:
            lines.append(_format_trade(trade))

    lines.append("=" * 50)
    return "\n".join(lines)


def _format_trade(trade: BacktestTrade) -> str:
    return (
        f"{trade.entry_time:%Y-%m-%d %H:%M} | {trade.direction.value:4} | "
        f"entry={trade.entry_price:.2f} exit={trade.exit_price:.2f} | "
        f"pnl={trade.pnl_points:+.1f} pts ({trade.exit_reason.value})"
    )
