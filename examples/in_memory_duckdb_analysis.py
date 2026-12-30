"""Single-run in-memory DuckDB analysis on explicit backward-adjusted A-share bars.

Fetches adjusted daily bars via the SparkData online API into memory, runs an
in-memory DuckDB SQL summary directly over the pandas DataFrame, and releases
all data on exit without writing any database or Parquet files to disk.

Terms notice: Standard SparkData subscriptions provide online API-as-a-Service
access only (temporary in-memory processing released upon task completion or
24 hours per record, whichever comes first; no persistent local database).
See https://spark-data.cn/en/legal/terms#data-license.

Usage:
    pip install "sparkdata[pandas]>=0.3.3" duckdb
    export SPARKDATA_API_KEY="your_api_key"
    python examples/in_memory_duckdb_analysis.py
"""

from __future__ import annotations

import duckdb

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


def _reset_at(err: SparkDataError) -> str | None:
    if isinstance(err.details, dict):
        value = err.details.get("reset_at")
        return value if isinstance(value, str) and value else None
    return None


def run_in_memory_summary(
    symbols: list[str],
    start: str,
    end: str,
    adjustment: str = "backward",
) -> None:
    with SparkData(timeout=30.0) as client:
        df = client.bars(
            symbols,
            start=start,
            end=end,
            timeframe="1d",
            adjustment=adjustment,
            as_df=True,
        )

    if df.empty:
        print("No bars returned for the requested window.")
        return

    with duckdb.connect(":memory:") as conn:
        conn.register("bars_df", df)
        summary = conn.sql(
            """
            SELECT instrument_id,
                   adjustment,
                   COUNT(*) AS trading_days,
                   MIN(trading_date) AS first_day,
                   MAX(trading_date) AS last_day,
                   ROUND(AVG(close), 2) AS avg_close,
                   SUM(CASE WHEN close IS NULL THEN 1 ELSE 0 END) AS null_close_count
            FROM bars_df
            GROUP BY instrument_id, adjustment
            ORDER BY instrument_id
            """
        ).df()
    print(summary.to_string(index=False))


def main() -> None:
    try:
        run_in_memory_summary(
            ["XSHG:600519", "XSHE:000001"],
            start="2025-01-01",
            end="2025-12-31",
            adjustment="backward",
        )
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
