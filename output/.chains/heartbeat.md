Priority Brief — 2026-12-04

Focus today:
1. Buy OpenRouter credits — lifts free tier 50→1000 req/day, fixes 33-46% fleet success rates across 5+ skills (digest 43%, token-movers 55%, skill-repair 39%, heartbeat 62%, price-alert 74% with 1 failure)
2. Merge PR 27 + 26 — quota trims to ease gateway load; both still open 20-33d stale (PR 27: price-alert 2-hourly, PR 26: token-movers quota reduction)
3. Fix github-monitor PR query — read:org scope error broke GraphQL query on 2026-09-24/2026-10-16; working shape documented in Gateway Quota topic

Since yesterday:
- [stuck]: github-monitor and digest both at 1+ consecutive failures (github-monitor: 1, digest: 2); price-alert has 1 failure but is recovering (1 consecutive)
- [stuck]: PR 27 (price-alert 2-hourly quota trim) and PR 26 (token-movers quota reduction) still open 20-33d stale, blocking fleet-wide quota optimization

Running today:
- token-movers @ 12:00 UTC