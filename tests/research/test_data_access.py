from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone

import pytest

from arya.research.data_access import load_cached_ohlcv


def _make_cache(path):
    connection = sqlite3.connect(path)
    connection.execute(
        """CREATE TABLE ohlcv_cache (
            symbol TEXT NOT NULL, market TEXT NOT NULL, timeframe TEXT NOT NULL,
            payload TEXT NOT NULL, updated_at TEXT NOT NULL,
            PRIMARY KEY (symbol, market, timeframe)
        )"""
    )
    payload = json.dumps([
        {
            "timestamp": datetime(2026, 1, 2, tzinfo=timezone.utc).isoformat(),
            "open": 10, "high": 12, "low": 9, "close": 11, "volume": 100,
        }
    ])
    connection.execute(
        "INSERT INTO ohlcv_cache VALUES (?, ?, ?, ?, ?)",
        ("FOOLAD", "stock", "1d", payload, "2026-01-02T00:00:00Z"),
    )
    connection.commit()
    connection.close()


def test_load_cached_ohlcv_returns_requested_series(tmp_path):
    db_path = tmp_path / "arya.db"
    _make_cache(db_path)
    result = load_cached_ohlcv(db_path, "FOOLAD", "stock", "1d")
    assert result is not None
    assert result.symbol.ticker == "FOOLAD"
    assert result.symbol.market == "stock"
    assert result.timeframe == "1d"
    assert len(result.candles) == 1
    assert result.candles[0].close == 11.0


def test_missing_cache_key_returns_none(tmp_path):
    db_path = tmp_path / "arya.db"
    _make_cache(db_path)
    assert load_cached_ohlcv(db_path, "UNKNOWN", "stock", "1d") is None


def test_database_is_not_modified(tmp_path):
    db_path = tmp_path / "arya.db"
    _make_cache(db_path)
    before = db_path.read_bytes()
    load_cached_ohlcv(db_path, "FOOLAD", "stock", "1d")
    assert db_path.read_bytes() == before


def test_missing_database_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_cached_ohlcv(tmp_path / "missing.db", "FOOLAD", "stock", "1d")


def test_database_without_arya_cache_table_is_rejected(tmp_path):
    db_path = tmp_path / "other.db"
    sqlite3.connect(db_path).close()
    with pytest.raises(RuntimeError, match="does not contain ARYA ohlcv_cache"):
        load_cached_ohlcv(db_path, "FOOLAD", "stock", "1d")
