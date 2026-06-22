import logging
import sys

from trading_bot.backtest.config import BacktestSettings
from trading_bot.brokers.ig_markets import IGMarketsBroker


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    settings = BacktestSettings()

    missing = [
        name
        for name, value in [
            ("IG_USERNAME", settings.ig_username),
            ("IG_PASSWORD", settings.ig_password),
            ("IG_API_KEY", settings.ig_api_key),
            ("IG_ACCOUNT_NUMBER", settings.ig_account_number),
        ]
        if not value
    ]
    if missing:
        print("Variables manquantes dans .env :", ", ".join(missing))
        sys.exit(1)

    broker = IGMarketsBroker(
        username=settings.ig_username,
        password=settings.ig_password,
        api_key=settings.ig_api_key,
        account_type=settings.ig_account_type,
        account_number=settings.ig_account_number,
        session_version=settings.ig_session_version,
    )

    print("Test de connexion IG...")
    print(f"  Utilisateur : {settings.ig_username}")
    print(f"  Compte      : {settings.ig_account_number}")
    print(f"  Type        : {settings.ig_account_type}")
    print(f"  Session     : v{settings.ig_session_version} (repli auto v2 si echec)")

    try:
        broker.connect()
    except RuntimeError as exc:
        print(exc)
        sys.exit(1)
    market = broker.service.fetch_market_by_epic(settings.epic)
    broker.disconnect()

    instrument = market.get("instrument", {})
    print("Connexion OK.")
    print(f"  Epic        : {settings.epic}")
    print(f"  Instrument  : {instrument.get('name', 'N/A')}")


if __name__ == "__main__":
    main()
