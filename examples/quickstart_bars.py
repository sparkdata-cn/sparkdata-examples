"""Authenticated multi-symbol daily OHLCV bars with RFC 9457 error handling.

Reads credentials from the SPARKDATA_API_KEY environment variable (never
hardcode API keys in source files). Demonstrates online in-memory fetching and
typed exception routing aligned with sparkdata>=0.3.3.

Usage:
    pip install "sparkdata>=0.3.3"
    export SPARKDATA_API_KEY="your_api_key"
    python examples/quickstart_bars.py
"""

from __future__ import annotations

from sparkdata import (
    AuthenticationError,
    FeatureNotPurchasedError,
    KeyExpiredError,
    PermissionDeniedError,
    QuotaExceededError,
    RateLimitError,
    ServerError,
    SparkData,
    SparkDataError,
    ValidationError,
)


def _reset_at(err: SparkDataError) -> str | None:
    if isinstance(err.details, dict):
        value = err.details.get("reset_at")
        return value if isinstance(value, str) and value else None
    return None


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
        except KeyExpiredError as err:
            # KeyExpiredError subclasses AuthenticationError and must be caught first.
            print(
                f"API key expired ({err.status} / {err.code}): "
                "issue a new key at https://spark-data.cn/console/api-keys"
            )
        except AuthenticationError as err:
            print(f"Authentication failed ({err.code}): check SPARKDATA_API_KEY, request_id={err.request_id}")
        except FeatureNotPurchasedError as err:
            print(f"Module not enabled ({err.module}): see {err.upgrade_url or 'https://spark-data.cn/plans'}")
        except QuotaExceededError as err:
            print(f"Quota limit reached ({err.code} / {err.dimension}): check https://spark-data.cn/console")
        except PermissionDeniedError as err:
            print(f"Access denied ({err.status} / {err.code}): {err}")
        except ValidationError as err:
            print(f"Invalid parameter or batch cap ({err.status} / {err.code}): {err}")
        except RateLimitError as err:
            if err.code in {"quota_daily_exhausted", "quota_monthly_exhausted"}:
                print(
                    f"Account quota exhausted ({err.code}): "
                    f"reset_at={_reset_at(err) or 'see https://spark-data.cn/console'}"
                )
            else:
                print(f"Rate limited ({err.code}): retry after {err.retry_after}s")
        except ServerError as err:
            # v0.3.3 client-side business response errors use code="operation_response_error".
            print(f"Server/operation error ({err.status} / {err.code}): {err}")
        except SparkDataError as err:
            print(f"API error ({err.status} / {err.code}): {err}")


if __name__ == "__main__":
    main()
