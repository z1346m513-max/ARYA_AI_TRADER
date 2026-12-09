"""Read-only access to the latest OHLCV cache snapshot.

This module deliberately does not instantiate AryaApp, a Provider, or OHLCVStore:
those paths can fetch data and/or write cache and provenance records. Research UI
consumers must explicitly point to an existing SQLite database.
"""
from __future__ import annotations

import json
import sqlite3
from datetime import datetime
from pathlib import Path

from arya.models.market_data import Candle, OHLCVSeries, Symbol


def load_cached_ohlcv(
    db_path: str | Path,
    ticker: str,
    market: str,
    timeframe: str,
) -> OHLCVSeries | None:
    """Load one cached series without creating, migrating, or writing the DB.

    Returns None when the requested cache key is absent. Raises
    FileNotFoundError for a missing database and RuntimeError when the
    expected ARYA cache table is unavailable. The current cache schema stores
    one replaceable snapshot per (ticker, market, timeframe), not full history.
    """
    path = Path(db_path).expanduser().resolve(strict=True)
    if not path.is_file():
        raise FileNotFoundError(path)

    connection = sqlite3.connect(f"{path.as_uri()}?mode=ro", uri=True)
    try:
        table = connection.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",
            ("ohlcv_cache",),
        ).fetchone()
        if table is None:
            raise RuntimeError("The selected database does not contain ARYA ohlcv_cache.")

        row = connection.execute(
            "SELECT payload FROM ohlcv_cache WHERE symbol=? AND market=? AND timeframe=?",
            (ticker, market, timeframe),
        ).fetchone()
    finally:
        connection.close()

    if row is None:
        return None

    try:
        payload = json.loads(row[0])
        candles = [
            Candle(
                timestamp=datetime.fromisoformat(item["timestamp"]),
                open=float(item["open"]),
                high=float(item["high"]),
                low=float(item["low"]),
                close=float(item["close"]),
                volume=float(item["volume"]),
            )
            for item in payload
        ]
    except (KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
        raise RuntimeError("The cached OHLCV payload is malformed.") from exc

    return OHLCVSeries(
        symbol=Symbol(ticker=ticker, market=market),
        timeframe=timeframe,
        candles=candles,
    )
