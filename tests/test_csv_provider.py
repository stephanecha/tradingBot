from pathlib import Path

from trading_bot.data.providers import CsvDataProvider


def test_csv_provider_loads_candles() -> None:
    path = Path(__file__).parent / "fixtures" / "sample_candles.csv"
    candles = CsvDataProvider(path).fetch_candles()

    assert len(candles) == 3
    assert candles[0].close == 18005.0
