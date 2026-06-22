from collections.abc import Sequence


def simple_moving_average(values: Sequence[float], period: int) -> list[float | None]:
    """Calcule une moyenne mobile simple. None tant que la fenêtre n'est pas pleine."""
    if period < 1:
        raise ValueError("period must be >= 1")

    result: list[float | None] = []
    for i in range(len(values)):
        if i + 1 < period:
            result.append(None)
        else:
            window = values[i + 1 - period : i + 1]
            result.append(sum(window) / period)
    return result
