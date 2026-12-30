"""Single-run in-memory SQLite analysis preserving SQL NULL for missing values.

Uses Python's built-in `sqlite3.connect(":memory:")` to demonstrate ephemeral
SQL aggregation over SparkData daily bars without writing any `.sqlite` file to
disk. Missing or suspended values remain SQL NULL (never coerced to 0).

Terms notice: Standard SparkData subscriptions provide online API-as-a-Service
access only (temporary in-memory processing released upon task completion or
24 hours per record, whichever comes first; no persistent local database).
See https://spark-data.cn/en/legal/terms#data-license.

Usage:
    pip install "sparkdata>=0.3.3"
    export SPARKDATA_API_KEY="your_api_key"
    python examples/in_memory_sqlite_analysis.py
"""

from __future__ import annotations

import contextlib
import math
import sqlite3

from sparkdata import (
    AuthenticationError,
    FeatureNotPurchasedError,
    KeyExpiredError,
    QuotaExceededError,
    RateLimitError,
    ServerError,
    SparkData,
    SparkDataError,
)

UNIVERSE = ["XSHG:000001", "XSHG:600519", "XSHE:000001"]
START_DAY = "2025-11-01"
END_DAY = "2025-12-31"
ADJUSTMENT = "raw"


def _reset_at(err: SparkDataError) -> str | None:
    if isinstance(err.details, dict):
        value = err.details.get("reset_at")
        return value if isinstance(value, str) and value else None
    return None


def init_memory_schema(conn: sqlite3.Connection) -> None:
    conn.execute(
        """
        CREATE TABLE daily_bars (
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


def to_float(value: object) -> float | None:
    if value is None:
        return None
    try:
        parsed = float(str(value))
    except ValueError:
        return None
    return parsed if math.isfinite(parsed) else None


def analyze_in_memory(
    symbols: list[str],
    start_day: str = START_DAY,
    end_day: str = END_DAY,
    adjustment: str = ADJUSTMENT,
) -> None:
    with contextlib.closing(sqlite3.connect(":memory:")) as conn, SparkData(timeout=30.0) as client:
        init_memory_schema(conn)
        bars = client.bars(
            symbols,
            start=start_day,
            end=end_day,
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

        summary = conn.execute(
            """
            SELECT instrument_id,
                   adjustment,
                   COUNT(*) AS trading_days,
                   MIN(trading_date) AS first_day,
                   MAX(trading_date) AS last_day,
                   ROUND(AVG(close), 2) AS avg_close,
                   SUM(CASE WHEN close IS NULL THEN 1 ELSE 0 END) AS null_close_count
            FROM daily_bars
            GROUP BY instrument_id, adjustment
            ORDER BY instrument_id
            """
        ).fetchall()

        print(f"Loaded {len(rows)} bars into in-memory SQLite ({start_day} .. {end_day}):")
        for record in summary:
            print(
                f"  {record[0]} | adj={record[1]} | days={record[2]} | "
                f"{record[3]}..{record[4]} | avg_close={record[5]} | null_close={record[6]}"
            )


def main() -> None:
    try:
        analyze_in_memory(UNIVERSE)
    except KeyExpiredError as err:
        print(f"API key expired ({err.code}): issue a new key at https://spark-data.cn/console/api-keys")
    except AuthenticationError as err:
        print(f"Authentication failed ({err.code}): check SPARKDATA_API_KEY, request_id={err.request_id}")
    except FeatureNotPurchasedError as err:
        print(f"Module not enabled ({err.module}): see {err.upgrade_url or 'https://spark-data.cn/plans'}")
    except QuotaExceededError as err:
        print(f"Quota reached ({err.code}): check usage in https://spark-data.cn/console")
    except RateLimitError as err:
        if err.code in {"quota_daily_exhausted", "quota_monthly_exhausted"}:
            print(
                f"Account quota exhausted ({err.code}): "
                f"reset_at={_reset_at(err) or 'see https://spark-data.cn/console'}"
            )
        else:
            print(f"Rate limited ({err.code}): retry after {err.retry_after}s")
    except ServerError as err:
        print(f"Service/operation error ({err.status} / {err.code}): {err}")
    except SparkDataError as err:
        print(f"API error ({err.status} / {err.code}): {err}")


if __name__ == "__main__":
    main()
