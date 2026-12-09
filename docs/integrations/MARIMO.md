# Marimo research integration

- **Mission:** PM-MARIMO-ARYA-01
- **Status:** Initial read-only integration, submitted for owner review.

## Scope and safety boundary

The first Marimo page is a research-only viewer. It reads an existing SQLite database using SQLite URI mode=ro and queries only the existing ohlcv_cache table. It does not instantiate AryaApp, a Provider, or OHLCVStore; it does not fetch live market data, write cache/provenance records, run recommendations, or submit orders.

The current OHLCVStore schema uses (symbol, market, timeframe) as the primary key and replaces the payload on save. Consequently, the current cache contains at most one replaceable snapshot per key. It is not a historical archive and is not sufficient evidence for historical backtesting.

## Install in a separate environment

Use Python 3.11+ for the Marimo environment, separate from ARYA's base environment. From the repository root:

```powershell
py -3.11 -m venv .venv-marimo
.\\.venv-marimo\\Scripts\\python.exe -m pip install --upgrade pip
.\\.venv-marimo\\Scripts\\python.exe -m pip install -e .
.\\.venv-marimo\\Scripts\\python.exe -m pip install marimo
```

Run the notebook:

```powershell
.\\.venv-marimo\\Scripts\\marimo.exe edit notebooks\\marimo\\01_market_explorer.py
```

Or run it as an app:

```powershell
.\\.venv-marimo\\Scripts\\marimo.exe run notebooks\\marimo\\01_market_explorer.py
```

## Use

- Set the SQLite database path (default: data/database/arya.db).
- Enter the exact ticker, market (stock, crypto, or forex), and timeframe.
- The page displays a cached snapshot if one exists. A cache miss is reported; no Provider is called.

The page is not a trading dashboard and does not provide investment recommendations. A later historical-data/Backtesting milestone must define immutable historical storage, data provenance, corporate-action treatment where relevant, execution assumptions, costs, and leakage controls before performance claims are made.

## Tests

The offline tests in tests/research/test_data_access.py cover successful reads, cache misses, missing databases, incompatible databases, and byte-for-byte non-modification of the SQLite file. The Marimo UI itself must be launched in the separate environment for a manual smoke check.
