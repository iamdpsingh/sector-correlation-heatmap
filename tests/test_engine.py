from datetime import UTC, datetime

import pytest

from av_sector_correlation_heatmap.boundary import digest, execute


def calculate(sample, policy):
    for record in sample["records"]:
        record["payload_sha256"] = digest(record["payload"])
    return execute(sample, policy, "researcher", now=datetime(2026, 12, 5, 12, tzinfo=UTC))["data"]


def test_known_correlation_and_undefined_constant(sample, policy):
    d = calculate(sample, policy)
    assert d["observations"] == 3
    assert d["matrix"]["XLK"]["XLF"] == pytest.approx(1, abs=1e-12)
    assert d["matrix"]["XLK"]["FLAT"] is None
    assert d["unavailable_reasons"]["FLAT"]["FLAT"] == "constant_series"


def test_insufficient_history_is_unavailable_not_zero(sample, policy):
    sample["options"]["window"] = 30
    d = calculate(sample, policy)
    assert d["matrix"]["XLK"]["XLF"] is None
    assert d["unavailable_reasons"]["XLK"]["XLF"] == "insufficient_common_returns"


def test_missing_date_does_not_create_multiday_daily_return(sample, policy):
    sample["records"][0]["payload"]["closes"].pop(1)
    d = calculate(sample, policy)
    assert d["observations"] == 1
    assert d["matrix"]["XLK"]["XLF"] is None


@pytest.mark.parametrize("change", ["duplicate", "currency", "unsorted", "future"])
def test_bad_price_panel_rejected(sample, policy, change):
    h = sample["records"][0]["payload"]
    if change == "duplicate":
        h["closes"].append(h["closes"][-1])
    elif change == "currency":
        h["currency"] = "INR"
    elif change == "unsorted":
        h["closes"].reverse()
    elif change == "future":
        h["closes"][-1]["date"] = "2027-01-01"
    with pytest.raises(ValueError):
        calculate(sample, policy)


def test_negative_and_symmetric_correlation(sample, policy):
    sample["records"] = sample["records"][:2]
    for c, p in zip(
        sample["records"][1]["payload"]["closes"], ["100", "90", "81", "89.1"], strict=True
    ):
        c["price"] = p
    d = calculate(sample, policy)
    assert d["matrix"]["XLK"]["XLF"] == pytest.approx(-1, abs=1e-12)
    assert d["matrix"]["XLK"]["XLF"] == d["matrix"]["XLF"]["XLK"]
