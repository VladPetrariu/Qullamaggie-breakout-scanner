"""Tests for the yfinance download helpers in scanner.data (#12)."""

import numpy as np
import pandas as pd
import pytest

from scanner import backtest, data

_PRICES = ["Close", "High", "Low", "Open", "Volume"]


def _yf_frame(ok: list[str], failed: list[str] = (), n: int = 5) -> pd.DataFrame:
    """Shaped like yf.download output: (Price, Ticker) MultiIndex columns even
    for one ticker, with all-NaN columns for tickers that failed."""
    idx = pd.bdate_range(end="2026-07-28", periods=n, name="Date")
    cols = pd.MultiIndex.from_product([_PRICES, [*ok, *failed]], names=["Price", "Ticker"])
    df = pd.DataFrame(10.0, index=idx, columns=cols)
    for ticker in failed:
        df.loc[:, (slice(None), ticker)] = np.nan
    return df


@pytest.fixture
def fake_yf(monkeypatch):
    """Replace yf.download: each call pops the next list of tickers that succeed."""
    calls: list[list[str]] = []
    succeeds: list[set[str]] = []

    def download(tickers, **kwargs):
        calls.append(list(tickers))
        good = succeeds.pop(0)
        return _yf_frame([t for t in tickers if t in good], [t for t in tickers if t not in good])

    monkeypatch.setattr(data.yf, "download", download)
    monkeypatch.setattr(data, "CHUNK_RETRY_WAIT_S", 0)
    return calls, succeeds


def test_retry_asks_only_for_the_missing_tickers(fake_yf):
    calls, succeeds = fake_yf
    succeeds += [{"AAA"}, {"BBB", "CCC"}]
    result = data._download_chunk_with_retry(["AAA", "BBB", "CCC"], "1y")
    assert set(result) == {"AAA", "BBB", "CCC"}
    assert calls == [["AAA", "BBB", "CCC"], ["BBB", "CCC"]]


def test_retry_recovers_a_single_missing_ticker(fake_yf):
    calls, succeeds = fake_yf
    succeeds += [{"AAA"}, {"BBB"}]
    result = data._download_chunk_with_retry(["AAA", "BBB"], "1y")
    assert calls[1] == ["BBB"]
    assert list(result["BBB"].columns) == ["Open", "High", "Low", "Close", "Volume"]
    assert result["BBB"]["Close"].tolist() == [10.0] * 5


def test_no_retry_when_first_pass_is_complete(fake_yf):
    calls, succeeds = fake_yf
    succeeds += [{"AAA", "BBB"}]
    assert set(data._download_chunk_with_retry(["AAA", "BBB"], "1y")) == {"AAA", "BBB"}
    assert len(calls) == 1


def test_tickers_missing_after_retry_stay_missing(fake_yf):
    calls, succeeds = fake_yf
    succeeds += [{"AAA"}, set()]
    assert set(data._download_chunk_with_retry(["AAA", "BBB"], "1y")) == {"AAA"}
    assert len(calls) == 2


def test_single_ticker_with_flat_columns(monkeypatch):
    # yfinance before multi_level_index returned flat columns for one ticker.
    flat = _yf_frame(["AAA"]).droplevel("Ticker", axis=1)
    monkeypatch.setattr(data.yf, "download", lambda *a, **k: flat)
    assert set(data._download_chunk(["AAA"], "1y")) == {"AAA"}


@pytest.mark.parametrize(
    "soft, hard, expected",
    [
        (256, "inf", 8192),       # launchd
        (256, 4096, 4096),        # capped by the hard limit
        (1_048_576, "inf", None),  # already high enough — never lowered
        ("inf", "inf", None),
    ],
)
def test_raise_open_file_limit(monkeypatch, soft, hard, expected):
    resource = pytest.importorskip("resource")
    soft, hard = (resource.RLIM_INFINITY if v == "inf" else v for v in (soft, hard))
    calls = []
    monkeypatch.setattr(resource, "getrlimit", lambda which: (soft, hard))
    monkeypatch.setattr(resource, "setrlimit", lambda which, limits: calls.append(limits))
    data.raise_open_file_limit(8192)
    assert calls == ([] if expected is None else [(expected, hard)])


@pytest.mark.parametrize("second_download_ok", [True, False])
def test_backtest_redownloads_then_stops_on_partial_universe(
    monkeypatch, tmp_path, second_download_ok
):
    universe = [f"TK{i}" for i in range(20)]
    frame = pd.DataFrame({"Close": range(250)})
    partial = {t: frame for t in [*universe[:12], "SPY"]}
    full = {t: frame for t in [*universe, "SPY"]}
    forced = []

    def download(tickers, cache, *, period, force=False):
        forced.append(force)
        return full if force and second_download_ok else partial

    monkeypatch.setattr(backtest, "fetch_ticker_list", lambda cache: universe)
    monkeypatch.setattr(backtest, "download_prices", download)
    monkeypatch.setattr(backtest, "CACHE_DIR", tmp_path)
    monkeypatch.setattr(backtest, "BACKTEST_DIR", tmp_path)

    result = backtest._load_backtest_data()
    assert forced == [False, True]  # the retry must bypass the cached file
    assert result == ((universe, full) if second_download_ok else None)
