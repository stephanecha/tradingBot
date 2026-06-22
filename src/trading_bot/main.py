import logging
import sys

from trading_bot.brokers.ig_markets import IGMarketsBroker
from trading_bot.config.settings import get_settings
from trading_bot.engine.trading_engine import TradingEngine
from trading_bot.strategies.ma_crossover import MovingAverageCrossoverStrategy


def configure_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        handlers=[logging.StreamHandler(sys.stdout)],
    )


def build_engine() -> TradingEngine:
    settings = get_settings()
    broker = IGMarketsBroker(
        username=settings.ig_username,
        password=settings.ig_password,
        api_key=settings.ig_api_key,
        account_type=settings.ig_account_type,
        account_number=settings.ig_account_number,
        session_version=settings.ig_session_version,
    )
    strategy = MovingAverageCrossoverStrategy(
        fast_period=settings.fast_ma_period,
        slow_period=settings.slow_ma_period,
    )
    return TradingEngine(broker=broker, strategy=strategy, settings=settings)


def main() -> None:
    configure_logging()
    engine = build_engine()
    engine.run_forever()


if __name__ == "__main__":
    main()
