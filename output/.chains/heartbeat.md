Priority Brief — 2026-12-28

*Focus today*
1. **Buy OpenRouter credits** — why now: gateway quota exhaustion is the root cause of 33-46% fleet-wide failures; lifting free tier 50→1000 req/day would restore reliability
2. **Restore ambient heartbeat** — why now: the live P0/P1 fleet check has been dark since 2026-10-14; missing early failure detection creates blind spots
3. **Merge PRs 27 & 26** — why now: quota trims for price-alert and token-movers would immediately reduce gateway pressure on the overloaded GLM path

*Since yesterday*
- **WBTC ATH reached**: $50,048 at 12:35 UTC, then $50,214.49 at 20:00 UTC (ATH suppressed within 4h dedup window)
- **github-monitor failed again**: 3 consecutive failures (last success 2026-12-26T20:49:42Z, 2d ago)
- **Fleet health declining**: 3 of 6 enabled skills now below 50% success rate (digest 42%, token-movers 56%, skill-repair 39%)

*Running today*
- price-alert @ 03:00 UTC
- digest @ 14:00 UTC