"""Verify catalog discovery, explicit price adjustment echoing, and NaN handling.

Part 1 (catalog discovery) requires NO API key.
Part 2 (raw vs backward adjustment comparison in memory) runs automatically when
SPARKDATA_API_KEY is present in the environment.

Usage:
    pip install "sparkdata[pandas]>=0.3.3"
    python examples/catalog_and_adjustment_check.py
"""

from __future__ import annotations

import os

from sparkdata import (
    FeatureNotPurchasedError,
    QuotaExceededError,
    RateLimitError,
    SparkData,
    SparkDataError,
)


def main() -> None:
    with SparkData(timeout=30.0) as client:
        # 1. Dynamic catalog discovery (no API key needed)
        modules = client.catalog_modules()
        module_codes = [item["code"] for item in modules.get("items", [])]
        print("Catalog module codes:", module_codes)

        ops = client.catalog_operations(q="财务")
        items = ops.get("items", [])
        print(
            f"Matched operations for query '财务': {ops.get('total', len(items))} "
            f"(page 1 returned {len(items)})"
        )

        if not os.getenv("SPARKDATA_API_KEY"):
            print("Set SPARKDATA_API_KEY to run the raw vs backward adjustment comparison.")
            return

        # 2. Explicit adjustment echo & missing-value preservation check (in-memory only)
        try:
            raw_df = client.bars(
                ["XSHG:600519"],
                start="2025-01-01",
                end="2025-12-31",
                adjustment="raw",
                as_df=True,
            )
            hfq_df = client.bars(
                ["XSHG:600519"],
                start="2025-01-01",
                end="2025-12-31",
                adjustment="backward",
                as_df=True,
            )
            print("raw adjustment values:", raw_df["adjustment"].unique().tolist())
            print("backward adjustment values:", hfq_df["adjustment"].unique().tolist())
            print("raw null close count:", int(raw_df["close"].isna().sum()))
            print("backward null close count:", int(hfq_df["close"].isna().sum()))
        except FeatureNotPurchasedError as err:
            print(f"Module not enabled ({err.module}): {err.upgrade_url or 'https://spark-data.cn/plans'}")
        except (QuotaExceededError, RateLimitError) as err:
            print(f"Quota or rate limit reached ({err.status} / {err.code}): {err}")
        except SparkDataError as err:
            print(f"API error ({err.status} / {err.code}): {err}")


if __name__ == "__main__":
    main()
