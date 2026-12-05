"""Aligned rolling Pearson correlation over returns, with undefined cells preserved."""

import math
import statistics
from decimal import Decimal
from typing import Annotated, Literal

from pydantic import Field

from .boundary import Currency, Day, Identifier, Model, Positive

PROJECT_ID = "MDP-06"


class Close(Model):
    date: Day
    price: Positive


class History(Model):
    instrument: Identifier
    currency: Currency
    adjustment: Literal["split_dividend_adjusted"]
    closes: Annotated[list[Close], Field(min_length=2, max_length=10000)]


class Options(Model):
    window: Annotated[int, Field(ge=2, le=252)] = 30
    currency: Currency


def payload_schema():
    return History.model_json_schema()


def analyze(records, raw_options, as_of):
    options = Options.model_validate(raw_options)
    series = {}
    for record in records:
        history = History.model_validate(record.payload)
        if history.currency != options.currency or history.instrument in series:
            raise ValueError("Unique instruments in one currency required")
        dates = [c.date for c in history.closes]
        if dates != sorted(set(dates)) or dates[-1] > min(as_of.date(), record.published_at.date()):
            raise ValueError("Unique increasing eligible close dates required")
        series[history.instrument] = {c.date: c.price for c in history.closes}
    if not 2 <= len(series) <= 50:
        raise ValueError("Two to fifty sectors required")
    # Compute each asset's consecutive observed returns FIRST, then align date pairs.
    # Intersecting prices first can turn a missing daily observation into a multi-session return.
    returns = {}
    for name, values in series.items():
        dates = list(values)
        returns[name] = {
            (a, b): float(values[b] / values[a] - 1) for a, b in zip(dates, dates[1:], strict=False)
        }
    common = sorted(set.intersection(*(set(v) for v in returns.values())))
    common = common[-options.window :]
    names = sorted(series)
    matrix, reasons = {}, {}
    for left in names:
        matrix[left], reasons[left] = {}, {}
        x = [returns[left][d] for d in common]
        for right in names:
            y = [returns[right][d] for d in common]
            reason = None
            if len(common) < options.window:
                value, reason = None, "insufficient_common_returns"
            elif statistics.pvariance(x) == 0 or statistics.pvariance(y) == 0:
                value, reason = None, "constant_series"
            else:
                value = max(-1.0, min(1.0, statistics.correlation(x, y)))
                if not math.isfinite(value):
                    raise ValueError("Nonfinite correlation")
            matrix[left][right], reasons[left][right] = value, reason
    return {
        "currency": options.currency,
        "window": options.window,
        "observations": len(common),
        "date_pairs": common,
        "matrix": matrix,
        "unavailable_reasons": reasons,
        "scale": [-1, 1],
        "scientific_absolute_tolerance": str(Decimal("1e-12")),
    }, [
        "Pair-aligned consecutive observed returns; missing sessions are not forward filled.",
        "Pearson correlation is descriptive co-movement, not causality or a diversification guarantee.",
    ]
