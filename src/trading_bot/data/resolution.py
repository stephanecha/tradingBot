"""Conversion des resolutions IG <-> pandas pour trading-ig."""

IG_TO_PANDAS: dict[str, str] = {
    "SECOND": "1s",
    "MINUTE": "1Min",
    "MINUTE_2": "2Min",
    "MINUTE_3": "3Min",
    "MINUTE_5": "5Min",
    "MINUTE_10": "10Min",
    "MINUTE_15": "15Min",
    "MINUTE_30": "30Min",
    "HOUR": "1h",
    "HOUR_2": "2h",
    "HOUR_3": "3h",
    "HOUR_4": "4h",
    "DAY": "D",
    "WEEK": "W",
    "MONTH": "ME",
}


def normalize_resolution(resolution: str) -> str:
    """
    trading-ig attend un format pandas (ex: 5Min) et convertit vers IG (MINUTE_5).
    Accepte les deux formats en entree.
    """
    upper = resolution.strip().upper()
    if upper in IG_TO_PANDAS:
        return IG_TO_PANDAS[upper]
    return resolution
