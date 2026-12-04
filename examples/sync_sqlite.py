"""Idempotent incremental daily bar sync into a local SQLite database.

Features:
1. Primary key `(instrument_id, trading_date, adjustment)` prevents duplicates.
2. Detects the latest stored trading date per symbol and fetches only new days.
3. Preserves missing values as SQL NULL (never coerces missing fields to 0).
4. Reuses SDK built-in 429 Retry-After backoff automatically.

Usage:
    pip install sparkdata
    export SPARKDATA_API_KEY="your_api_key"
    python examples/sync_sqlite.py
"""

from __future__ import annotations

import sqlite3
from datetime import date, timedelta
from pathlib import Path

from sparkdata import SparkData

DB_PATH = Path("sparkdata_bars.sqlite")
UNIVERSE = ["XSHG:000001", "XSHG:600519", "XSHE:000001"]
DEFAULT_START = "2025-01-01"
ADJUSTMENT = "raw"


def init_db(conn: sqlite3.Connection) -> None:
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS daily_bars (
            instrument_id TEXT NOT NULL,
            trading_date  TEXT NOT NULL,
            open          REAL,
            high          REAL,
            low           REAL,
            close         REAL,
            volume        REAL,
            turnover      REAL,
            adjustment    TEXT NOT NULL,
            PRIMARY KEY (instrument_id, trading_date, adjustment)
        )
        """
    )
    conn.commit()


def latest_date(conn: sqlite3.Connection, symbol: str, adjustment: str) -> str | None:
    row = conn.execute(
        """
        SELECT MAX(trading_date)
        FROM daily_bars
        WHERE instrument_id = ? AND adjustment = ?
        """,
        (symbol, adjustment),
    ).fetchone()
    return row[0] if row and row[0] else None


def to_float(value: object) -> float | None:
    if value is None:
        return None
    try:
        return float(str(value))
    except ValueError:
        return None


def sync_universe(
    symbols: list[str],
    end_day: str | None = None,
    adjustment: str = ADJUSTMENT,
) -> None:
    target_end = end_day or date.today().isoformat()
    with sqlite3.connect(DB_PATH) as conn, SparkData() as client:
        init_db(conn)
        for symbol in symbols:
            last = latest_date(conn, symbol, adjustment)
            start_day = (
                (date.fromisoformat(last) + timedelta(days=1)).isoformat()
                if last
                else DEFAULT_START
            )
            if start_day > target_end:
                print(f"[skip] {symbol} ({adjustment}) already up to date through {last}")
                continue

            bars = client.bars(
                [symbol],
                start=start_day,
                end=target_end,
                timeframe="1d",
                adjustment=adjustment,
            )
            rows = [
                (
                    bar["instrument_id"],
                    bar.get("trading_date") or str(bar.get("event_time", ""))[:10],
                    to_float(bar.get("open")),
                    to_float(bar.get("high")),
                    to_float(bar.get("low")),
                    to_float(bar.get("close")),
                    to_float(bar.get("volume")),
                    to_float(bar.get("turnover")),
                    str(bar.get("adjustment", adjustment)),
                )
                for bar in bars
            ]
            conn.executemany(
                """
                INSERT OR REPLACE INTO daily_bars
                (instrument_id, trading_date, open, high, low, close, volume, turnover, adjustment)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                rows,
            )
            conn.commit()
            print(f"[done] {symbol}: wrote {len(rows)} rows ({start_day} .. {target_end})")


if __name__ == "__main__":
    sync_universe(UNIVERSE)
