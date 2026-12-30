"""10-second anonymous preview without an API key.

Fetches the public instrument list and recent daily OHLCV bars for the
Shanghai Composite Index (XSHG:000001).

Usage:
    pip install "sparkdata>=0.3.3"
    python examples/quickstart_free.py
"""

from __future__ import annotations

from sparkdata import SparkData


def main() -> None:
    with SparkData() as client:
        resolved = client.resolve_symbol("贵州茅台")
        print(
            "Symbol resolution:",
            resolved.get("match_status"),
            "->",
            resolved.get("resolved_instrument_id"),
        )

        whitelist = client.public_instruments()
        instruments = whitelist.get("instruments", [])
        print(f"Anonymous preview instruments available: {len(instruments)}")

        preview = client.public_daily_bars("XSHG:000001")
        bars = preview.get("bars", [])
        print(f"Fetched {len(bars)} daily bars | ETag: {preview.get('etag')}")
        if bars:
            latest = bars[-1]
            print(
                "Latest trading date:",
                latest.get("trading_date"),
                "| close:",
                latest.get("close"),
            )


if __name__ == "__main__":
    main()
