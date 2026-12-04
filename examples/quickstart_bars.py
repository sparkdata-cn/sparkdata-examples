"""Authenticated multi-symbol daily OHLCV bars with RFC 9457 error handling.

Reads credentials from the SPARKDATA_API_KEY environment variable (never
hardcode API keys in source files).

Usage:
    export SPARKDATA_API_KEY="your_api_key"
    python examples/quickstart_bars.py
"""

from __future__ import annotations

from sparkdata import (
    AuthenticationError,
    FeatureNotPurchasedError,
    QuotaExceededError,
    RateLimitError,
    SparkData,
    SparkDataError,
)


def main() -> None:
    # Automatically reads SPARKDATA_API_KEY from environment variables.
    with SparkData(timeout=20.0) as client:
        try:
            # Date-only `end` is inclusive; long ranges are automatically split.
            bars = client.bars(
                ["XSHG:000001", "XSHG:600519"],
                start="2025-01-01",
                end="2025-12-31",
                timeframe="1d",
                adjustment="raw",
            )
            print(f"Fetched {len(bars)} daily bars.")
            if bars:
                print("Last bar:", bars[-1])
        except AuthenticationError as err:
            print(f"Authentication failed ({err.code}): check SPARKDATA_API_KEY, request_id={err.request_id}")
        except FeatureNotPurchasedError as err:
            print(f"Module not enabled ({err.module}): see {err.upgrade_url}")
        except QuotaExceededError as err:
            print(f"Quota limit reached ({err.dimension}): limit={err.limit}")
        except RateLimitError as err:
            print(f"Rate limited ({err.code}): retry after {err.retry_after}s")
        except SparkDataError as err:
            print(f"API error ({err.status} / {err.code}): {err}")


if __name__ == "__main__":
    main()
