import argparse
import csv
import logging
import sys
from pathlib import Path

from trading_bot.backtest.config import BacktestSettings
from trading_bot.backtest.engine import BacktestEngine
from trading_bot.backtest.report import format_backtest_report
from trading_bot.brokers.ig_markets import IGMarketsBroker
from trading_bot.data.providers import CsvDataProvider, IGHistoricalDataProvider
from trading_bot.strategies.ma_crossover import MovingAverageCrossoverStrategy


def configure_logging(verbose: bool) -> None:
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        handlers=[logging.StreamHandler(sys.stdout)],
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Backtest de la stratégie MM crossover sur données historiques"
    )
    parser.add_argument(
        "--source",
        choices=["csv", "ig"],
        default="ig",
        help="Source des données (défaut: ig)",
    )
    parser.add_argument(
        "--csv",
        type=Path,
        help="Chemin du fichier CSV (requis si --source csv)",
    )
    parser.add_argument(
        "--export-trades",
        type=Path,
        help="Exporte tous les trades dans un CSV",
    )
    parser.add_argument("-v", "--verbose", action="store_true")
    return parser


def _load_data(args: argparse.Namespace, settings: BacktestSettings):
    if args.source == "csv":
        if not args.csv:
            raise SystemExit("Erreur : --csv est requis avec --source csv")
        return CsvDataProvider(args.csv).fetch_candles()

    if not all([settings.ig_username, settings.ig_password, settings.ig_api_key]):
        raise SystemExit(
            "Erreur : IG_USERNAME, IG_PASSWORD et IG_API_KEY requis pour --source ig"
        )

    broker = IGMarketsBroker(
        username=settings.ig_username,
        password=settings.ig_password,
        api_key=settings.ig_api_key,
        account_type=settings.ig_account_type,
        account_number=settings.ig_account_number,
        session_version=settings.ig_session_version,
    )
    provider = IGHistoricalDataProvider(
        broker=broker,
        epic=settings.epic,
        resolution=settings.resolution,
        count=settings.backtest_candle_count,
    )
    return provider.fetch_candles()


def export_trades(path: Path, result) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(
            [
                "entry_time",
                "exit_time",
                "direction",
                "entry_price",
                "exit_price",
                "pnl_points",
                "pnl",
                "exit_reason",
            ]
        )
        for trade in result.trades:
            writer.writerow(
                [
                    trade.entry_time.isoformat(),
                    trade.exit_time.isoformat(),
                    trade.direction.value,
                    trade.entry_price,
                    trade.exit_price,
                    trade.pnl_points,
                    trade.pnl,
                    trade.exit_reason.value,
                ]
            )


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    configure_logging(args.verbose)

    settings = BacktestSettings()
    candles = _load_data(args, settings)
    logging.info("%d bougies chargées", len(candles))

    strategy = MovingAverageCrossoverStrategy(
        fast_period=settings.fast_ma_period,
        slow_period=settings.slow_ma_period,
    )
    engine = BacktestEngine(
        strategy=strategy,
        take_profit_points=settings.take_profit_points,
        stop_loss_points=settings.stop_loss_points,
        position_size=settings.position_size,
        initial_capital=settings.backtest_initial_capital,
    )
    result = engine.run(candles)

    print(format_backtest_report(result))

    if args.export_trades:
        export_trades(args.export_trades, result)
        logging.info("Trades exportés vers %s", args.export_trades)


if __name__ == "__main__":
    main()
