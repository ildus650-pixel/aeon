*Priority Brief — 2026-12-12*

*Focus today*
1. Buy OpenRouter credits — why now: fleet still capped 50/day free tier; digest 42%, skill-repair 40% lifetime success
2. Merge or close stale PRs #26/#27 — why now: quota trims open since Oct 10/13; 10+ open PRs, dependabot stack aging
3. Fix heartbeat cron var — why now: `var: "brief"` keeps status page dark since Oct 14; page still shows Oct 20 🔴 DEGRADED

*Since yesterday*
- [moved]: token-movers ran again Dec 10 20:18 UTC after 3-day gap; latest run broad risk-off, BTC −4.7% [TRENDING+DOWN MAJOR] on $34.3B volume; SWORDCAT +251% PUMP-RISK
- [stuck]: PR backlog unchanged — [#26 quota trim](https://github.com/ildus650-pixel/aeon/pull/26) (Oct 10) and [#27 quota trim](https://github.com/ildus650-pixel/aeon/pull/27) (Oct 13) still open; dependabot [#29](https://github.com/ildus650-pixel/aeon/pull/29)–[#33](https://github.com/ildus650-pixel/aeon/pull/33) aging
- [stuck]: `github-monitor` PR query still dies on `read:org` scope error; workaround GraphQL query in use since Oct 16
- [quiet]: price-alert hourly healthy — WBTC ~$47.5K (24h ±1.9%), ATH $67.9K (Dec 1) unchanged, no gates fired

*Watch*
- [BTC ~$47.3K, −10% 7d after Fed Dec 9 hike to 4.00–4.25%; F&G extreme fear; spot ETFs net −$566M Dec despite $803M 3-day inflow] — implication for focus #1: quota fix prevents 429 deaths during vol spikes
- [SEC proposed broker-dealer custody rules for crypto Dec 8; FDIC GENIUS stablecoin rule effective Jan 18 2027] — no direct action; tracked for digest context

*Running today*
- price-alert @ hourly (:00 UTC) — next ~18:00 UTC
- heartbeat @ 08:00 UTC (this run, brief mode)
- token-movers @ 12:00 UTC
- digest @ 14:00 UTC
- github-monitor @ 09:00 UTC
