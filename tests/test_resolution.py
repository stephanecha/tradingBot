from trading_bot.data.resolution import normalize_resolution


def test_ig_resolution_is_converted() -> None:
    assert normalize_resolution("MINUTE_5") == "5Min"
    assert normalize_resolution("HOUR") == "1h"


def test_pandas_resolution_is_unchanged() -> None:
    assert normalize_resolution("5Min") == "5Min"
    assert normalize_resolution("15Min") == "15Min"
