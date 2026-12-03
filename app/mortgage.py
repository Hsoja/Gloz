"""Illustrative mortgage estimate. Pure arithmetic: no rates are fetched and nothing is stored."""

from __future__ import annotations

# Allow-listed choices keep the query string predictable.
DOWN_PERCENTS = (5, 10, 15, 20, 25, 35)
YEARS = (15, 20, 25, 30)
DEFAULT_DOWN = 20
DEFAULT_YEARS = 25
DEFAULT_RATE = 5.0  # an example figure, not a quote
MIN_RATE, MAX_RATE = 0.0, 20.0


def _choice(value: str | None, allowed: tuple[int, ...], default: int) -> int:
    for option in allowed:
        if value == str(option):
            return option
    return default


def _rate(value: str | None) -> float:
    if not value or len(value) > 5:
        return DEFAULT_RATE
    try:
        rate = float(value)
    except ValueError:
        return DEFAULT_RATE
    # NaN and infinity fail this comparison too.
    return rate if MIN_RATE <= rate <= MAX_RATE else DEFAULT_RATE


def estimate(price: int, args) -> dict:
    """Monthly payment using semi-annual compounding, the Canadian fixed-rate convention."""
    down_percent = _choice(args.get("down"), DOWN_PERCENTS, DEFAULT_DOWN)
    years = _choice(args.get("years"), YEARS, DEFAULT_YEARS)
    rate = _rate(args.get("rate"))

    down = round(price * down_percent / 100)
    principal = price - down
    months = years * 12
    monthly_rate = (1 + rate / 200) ** (1 / 6) - 1
    if monthly_rate == 0:
        payment = principal / months
    else:
        payment = principal * monthly_rate / (1 - (1 + monthly_rate) ** -months)

    return {
        "down_percent": down_percent,
        "years": years,
        "rate": rate,
        "down": down,
        "principal": principal,
        "monthly": round(payment),
        "interest": round(payment * months - principal),
    }
