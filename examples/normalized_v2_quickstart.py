"""Normalized v2 semantic layer & symbol resolution quickstart (sparkdata>=0.3.3).

Part 1 (symbol resolution) requires NO API key for public sample instruments
(setting SPARKDATA_API_KEY automatically unlocks full-market resolution).
Part 2 demonstrates the normalized `/v2/*` semantic helpers in memory, returning
canonical instrument IDs, snake_case columns, and explicit CNY / share units:
- normalized_capital_flow()  -> /v2/flows/capital-daily (suspension pseudo-zeros cleaned to NaN)
- normalized_valuation()     -> /v2/fundamentals/valuation-daily (market cap in CNY, shares in shares)
- normalized_financial_pit() -> /v2/fundamentals/financial-pit (aligned by actual announcement date;
  v0.3.3 aligns consolidated total_liabilities_cny & total_equity_cny mapping)

Usage:
    pip install "sparkdata[pandas]>=0.3.3"
    export SPARKDATA_API_KEY="your_api_key"
    python examples/normalized_v2_quickstart.py
"""

from __future__ import annotations

import os

from sparkdata import (
    FeatureNotPurchasedError,
    QuotaExceededError,
    RateLimitError,
    ServerError,
    SparkData,
    SparkDataError,
)


def main() -> None:
    with SparkData(timeout=30.0) as client:
        # 1. One-step symbol disambiguation (works keyless for public samples; full-market with key)
        resolved = client.resolve_symbol("贵州茅台")
        print(
            "Symbol resolution:",
            resolved.get("match_status"),
            "->",
            resolved.get("resolved_instrument_id"),
        )

        if not os.getenv("SPARKDATA_API_KEY"):
            print(
                "Set SPARKDATA_API_KEY to run normalized capital flow, valuation, "
                "and point-in-time (PIT) financial statement examples."
            )
            return

        symbol = resolved.get("resolved_instrument_id") or "XSHG:600519"

        # 2. Normalized daily capital flow (unified CNY yuan, suspended days kept as NaN)
        try:
            stock_flow = client.normalized_capital_flow(
                [symbol],
                start="2025-11-01",
                end="2025-12-31",
                scope="stock",
                as_df=True,
            )
            cols = [
                c
                for c in (
                    "instrument_id",
                    "trading_date",
                    "turnover_cny",
                    "main_net_inflow_cny",
                    "super_large_net_inflow_cny",
                    "large_net_inflow_cny",
                )
                if c in stock_flow.columns
            ]
            print("\n[normalized_capital_flow | scope=stock] tail:")
            print(stock_flow[cols].tail(3).to_string(index=False))

            # Shenwan SW2021 6-digit industry code (e.g. 480000 = Banking)
            industry_flow = client.normalized_capital_flow(
                ["480000"],
                start="2025-11-01",
                end="2025-12-31",
                scope="industry",
                as_df=True,
            )
            ind_cols = [
                c
                for c in (
                    "target_id",
                    "target_name",
                    "trading_date",
                    "turnover_cny",
                    "main_net_inflow_cny",
                )
                if c in industry_flow.columns
            ]
            print("\n[normalized_capital_flow | scope=industry (SW2021 480000)] tail:")
            print(industry_flow[ind_cols].tail(3).to_string(index=False))
        except FeatureNotPurchasedError as err:
            print(f"[skip capital flow] module not enabled ({err.module}): {err.upgrade_url or 'https://spark-data.cn/plans'}")
        except (QuotaExceededError, RateLimitError) as err:
            print(f"[capital flow limit] ({err.status} / {err.code}): {err}")
        except ServerError as err:
            print(f"[capital flow service error] ({err.status} / {err.code}): {err}")
        except SparkDataError as err:
            print(f"[capital flow error] ({err.status} / {err.code}): {err}")

        # 3. Normalized daily valuation & share counts (CNY market cap, share counts in shares)
        try:
            valuation = client.normalized_valuation(
                [symbol],
                start="2025-11-01",
                end="2025-12-31",
                as_df=True,
            )
            val_cols = [
                c
                for c in (
                    "instrument_id",
                    "trading_date",
                    "pe_ttm",
                    "pb",
                    "total_market_cap_cny",
                    "float_shares",
                )
                if c in valuation.columns
            ]
            print("\n[normalized_valuation] tail:")
            print(valuation[val_cols].tail(3).to_string(index=False))
        except FeatureNotPurchasedError as err:
            print(f"[skip valuation] module not enabled ({err.module}): {err.upgrade_url or 'https://spark-data.cn/plans'}")
        except (QuotaExceededError, RateLimitError) as err:
            print(f"[valuation limit] ({err.status} / {err.code}): {err}")
        except ServerError as err:
            print(f"[valuation service error] ({err.status} / {err.code}): {err}")
        except SparkDataError as err:
            print(f"[valuation error] ({err.status} / {err.code}): {err}")

        # 4. Point-in-Time (PIT) financial summary aligned by actual announcement date
        try:
            pit_fin = client.normalized_financial_pit(
                [symbol],
                start="2024-01-01",
                end="2025-12-31",
                view="first_announced",
                as_of="2026-04-30",
                as_df=True,
            )
            pit_cols = [
                c
                for c in (
                    "instrument_id",
                    "report_period",
                    "announce_date",
                    "view",
                    "revenue_cny",
                    "net_profit_parent_cny",
                    "total_liabilities_cny",
                    "total_equity_cny",
                )
                if c in pit_fin.columns
            ]
            print("\n[normalized_financial_pit | view=first_announced, as_of=2026-04-30]:")
            print(pit_fin[pit_cols].tail(4).to_string(index=False))
        except FeatureNotPurchasedError as err:
            print(f"[skip financial PIT] module not enabled ({err.module}): {err.upgrade_url or 'https://spark-data.cn/plans'}")
        except (QuotaExceededError, RateLimitError) as err:
            print(f"[financial PIT limit] ({err.status} / {err.code}): {err}")
        except ServerError as err:
            print(f"[financial PIT service error] ({err.status} / {err.code}): {err}")
        except SparkDataError as err:
            print(f"[financial PIT error] ({err.status} / {err.code}): {err}")


if __name__ == "__main__":
    main()
