"""Verify catalog discovery, explicit price adjustment echoing, and NaN handling.

Part 1 (catalog discovery) requires NO API key.
Part 2 (raw vs backward adjustment comparison) runs automatically when
SPARKDATA_API_KEY is present in the environment.

Usage:
    pip install "sparkdata[pandas]"
    python examples/catalog_and_adjustment_check.py
"""

from __future__ import annotations

import os

from sparkdata import SparkData


def main() -> None:
    with SparkData() as client:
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

        # 2. Explicit adjustment echo & missing-value preservation check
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


if __name__ == "__main__":
    main()
