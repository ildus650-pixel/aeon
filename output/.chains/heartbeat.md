*Priority Brief — 2026-12-02*

*Focus today*

1. Buy OpenRouter credits — why now: ISS-8/ISS-11 systemic failures (5+ skills at 33-46% success rates, 429 quota errors). Lifting free tier 50→1000 req/day fixes the fleet-wide bottleneck.

2. Merge PR 27 + 26 — why now: both still open 20-33 days stale. PR 27 cuts price-alert schedule to 2-hourly to ease quota exhaustion; PR 26 reduces token-movers quota exhaustion via rate-limiting.

3. Fix github-monitor PR query — why now: needs GraphQL shape replacement for `gh pr list` scope error to avoid read:org cost errors.

*Since yesterday*

- [merged]: 0 PRs merged (PR 27 still open 20d, PR 26 still open 33d)
- [stuck]: github-monitor PR query failing on read:org scope; now resolved per cron-state (success_rate=0.71, 0 consecutive failures)

*Watch*

*(none — no headlines from WebSearch due to 529 errors)*

*Running today*

- digest @ 14:00 UTC
- heartbeat @ 08:00 UTC (brief mode)
- github-monitor @ 09:00 UTC
- price-alert @ *:00 UTC
- skill-repair (reactive)
- token-movers @ 12:00 UTC