## Summary

- **Mode:** Movers scan (default) — Source: CoinGecko global
- **Var:** `<none>` (empty)
- **Status:** COINGECKO_UNAVAILABLE
- **What happened:** Both CoinGecko endpoints (markets and trending) returned HTTP 529 errors (service overloaded)
- **Action taken:** Skipped partial data generation; sent status notification; logged failure to `memory/logs/2026-12-24.md`

The CoinGecko API was overloaded during this run, preventing market data collection. Per the skill instructions, I aborted and sent a concise status message instead of publishing a stale or partial report.
