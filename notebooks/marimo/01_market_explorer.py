"""ARYA cached-market explorer. This notebook is intentionally read-only."""

import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    from arya.research.data_access import load_cached_ohlcv
    return load_cached_ohlcv, mo


@app.cell
def _(mo):
    title = mo.md(
        """# ARYA · Market Explorer
        **Read-only research view** — reads an existing ARYA SQLite cache.
        It does not call market providers, run the trading pipeline, save data, or place orders.
        """
    )
    db_path_input = mo.ui.text(value="data/database/arya.db", label="SQLite database path")
    ticker_input = mo.ui.text(value="FOOLAD", label="Ticker")
    market_input = mo.ui.dropdown(
        options=["stock", "crypto", "forex"], value="stock", label="Market"
    )
    timeframe_input = mo.ui.text(value="1d", label="Timeframe")
    controls = mo.hstack(
        [ticker_input, market_input, timeframe_input], align="end"
    )
    return controls, db_path_input, market_input, ticker_input, timeframe_input, title


@app.cell
def _(db_path_input, load_cached_ohlcv, market_input, mo, ticker_input, timeframe_input):
    ticker_value = ticker_input.value
    market_value = market_input.value
    timeframe_value = timeframe_input.value
    try:
        series = load_cached_ohlcv(
            db_path_input.value, ticker_value, market_value, timeframe_value
        )
    except FileNotFoundError:
        result = mo.md(
            "**Database not found.** Enter the path to an existing ARYA SQLite database."
        )
    except (RuntimeError, ValueError) as exc:
        result = mo.md(f"**Unable to read cache:** {exc}")
    else:
        if series is None:
            result = mo.md(
                "No cached snapshot was found for this ticker, market, and timeframe. "
                "This view will not fetch data automatically."
            )
        else:
            frame = series.to_dataframe().reset_index()
            latest = frame.iloc[-1]
            result = mo.vstack(
                [
                    mo.md(
                        f"**{ticker_value} · {market_value} · {timeframe_value}**  \n"
                        f"Rows: {len(frame)} · Last close: {latest['close']} · "
                        f"Last timestamp: {latest['timestamp']}"
                    ),
                    mo.ui.table(frame, selection=None),
                    mo.md(
                        "**Data limitation:** ARYA's current ohlcv_cache replaces the "
                        "snapshot for each key. This table is not a complete historical "
                        "dataset and must not be used to claim backtest coverage."
                    ),
                ]
            )
    return result


@app.cell
def _(controls, db_path_input, mo, result, title):
    mo.vstack([title, db_path_input, controls, result])
    return


if __name__ == "__main__":
    app.run()
