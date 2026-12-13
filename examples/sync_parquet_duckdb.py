"""Export adjusted A-share daily bars to Parquet and query zero-copy with DuckDB.

Uses explicit backward adjustment (`adjustment="backward"`) so historical return
series remain reproducible across future dividend/split events.

Usage:
    pip install "sparkdata[pandas]" pyarrow duckdb
    export SPARKDATA_API_KEY="your_api_key"
    python examples/sync_parquet_duckdb.py
"""

from __future__ import annotations

from pathlib import Path

from sparkdata import SparkData

DATA_DIR = Path("parquet_bars")


def export_parquet(
    symbols: list[str],
    start: str,
    end: str,
    adjustment: str = "backward",
) -> Path:
    out_dir = DATA_DIR / f"adj={adjustment}"
    out_dir.mkdir(parents=True, exist_ok=True)
    with SparkData() as client:
        df = client.bars(
            symbols,
            start=start,
            end=end,
            timeframe="1d",
            adjustment=adjustment,
            as_df=True,
        )
    out_file = out_dir / f"bars_{start}_{end}.parquet"
    df.to_parquet(out_file, index=False)
    print(f"Exported {len(df)} rows (adjustment={adjustment}) -> {out_file}")
    return out_file


def query_with_duckdb(parquet_glob: str) -> None:
    import duckdb

    summary = duckdb.sql(
        f"""
        SELECT instrument_id,
               adjustment,
               COUNT(*) AS trading_days,
               MIN(trading_date) AS first_day,
               MAX(trading_date) AS last_day,
               ROUND(AVG(close), 2) AS avg_close,
               SUM(CASE WHEN close IS NULL THEN 1 ELSE 0 END) AS null_close_count
        FROM read_parquet('{parquet_glob}')
        GROUP BY instrument_id, adjustment
        ORDER BY instrument_id
        """
    ).df()
    print(summary.to_string(index=False))


if __name__ == "__main__":
    parquet_path = export_parquet(
        ["XSHG:600519", "XSHE:000001"],
        start="2025-01-01",
        end="2025-12-31",
        adjustment="backward",
    )
    query_with_duckdb((parquet_path.parent / "*.parquet").as_posix())
