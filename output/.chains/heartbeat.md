ℹ️ Priority Brief — 2026-12-09

*Priority Brief — 2026-12-09*

*Focus today*
1. Buy OpenRouter credits ($10 lifts 50→1000 req/day) — why now: Dec 8 429s killed digest/repair; rates still digest 42%, repair 40%
2. Clear stale PRs #10/#11/#13, merge or close #26/#27 — why now: repairs blocked Dec 8+9; quota trims unmerged 57 days
3. Restore ambient heartbeat on the 08:00 cron (`aeon.yml` var still `"brief"`) — why now: P0 checks + status page dark since 2026-10-14

*Since yesterday*
- Fleet bounced at the daily reset: price-alert, github-monitor, digest, skill-repair all succeeded 01:38–01:40Z today after the Dec 8 16:02Z `free-models-per-day` 429 — reset, not a fix
- skill-repair: `REPAIR_BLOCKED` again today — 3 stale digest PRs (#10, #11, #13) block any new repair PR; ISS-11 updated
- token-movers: last success Dec 6 23:17Z, no Dec 7–9 run logged despite daily 12:00Z schedule — overdue today
- PR backlog unchanged: #26/#27 untouched since Oct 10/13; dependabot #29–#33 (Dec 1) also unmerged
- Digest sent today (Bitcoin Security Consortium lead); price-alert quiet — WBTC $47,671, +5.35% 24h, ATH $67,958 unchanged

*Watch*
- BTC +5.11% to ~$49,715 today ahead of the Fed decision, ETF inflows >$600M in 2 days after >$7B outflows — implication for focus #3/running today: expect token-movers/price-alert volatility around the decision; tracked WBTC is off its ATH, gates still quiet

*Running today*
- token-movers @ 12:00 UTC (overdue — no run logged)
- digest @ 14:00 UTC
- price-alert hourly (last: quiet, no gates)
- github-monitor @ 09:00 UTC (done — success; aeonfun/aeon#1429 idle >48h flagged INFO)