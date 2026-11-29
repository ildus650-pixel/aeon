*Priority Brief — 2026-11-29*

*Focus today*

1. Buy OpenRouter credits — lifts free tier 50→1000 req/day, fixes 33-46% fleet-wide failure rates
2. Restore ambient heartbeat cron — P0/P1 checks dark since 2026-10-14, fleet health invisible
3. Merge PR #27 + #26 — quota trims (price-alert 2-hourly, token-movers rate-limit fix)

*Since yesterday*

- **What moved:** OpenRouter quota exhaustion root-caused, heartbeat briefly restored (2026-11-19), PR #27/#26 opened to reduce quota consumption
- **Stuck:** github-monitor PR query scope error persists (10 skill-repair PRs pending, oldest 10d), XAI_API_KEY unusable, digest 44% success rate with 3 consecutive failures
- **Running today:** github-monitor at 9 AM, token-movers at 12 PM, digest at 2 PM, price-alert hourly, skill-repair on consecutive_failures

*Watch*

WebSearch and CoinGecko hitting 529 overload — RSS/Atom feeds now primary source class; digest returns partial data when endpoints fail
