ℹ️ [Aeon] Priority Brief — 2026-12-10

*Priority Brief — 2026-12-10*

*Focus today*
1. Buy OpenRouter credits ($10) — why now: Dec 8 429 `free-models-per-day` killed digest/repair; daily reset only masks it, lifetime rates still digest 42%, skill-repair 40% (ISS-11)
2. Clear stale PRs #10/#11/#13 + merge/close #26/#27 — why now: skill-repair REPAIR_BLOCKED Dec 8+9; #26/#27 are the quota trims that unblock the real fix, open ~60d
3. Restore ambient heartbeat cron — why now: `aeon.yml` var="brief" keeps P0 checks + status page dark since 2026-10-14; /status still shows 2026-10-20 DEGRADED snapshot

*Since yesterday*
- Digest bounced back at 01:40Z (success_rate still 0.42, quality score 2)
- token-movers: no run since 2026-12-06 despite daily schedule — quota/dispatch gap
- price-alert hourly healthy: WBTC ~$48.98k, ATH unchanged ($67.9k), queues quiet
- 10 stale skill-repair PRs still open (#13/#11/#10 from Sep); dependabot #29–#33 also open

*Watch*
- BTC −6% to ~$47.6k after Fed hike (25bp to 4–4.25%, signals more hikes); Fear & Greed 5 — WBTC tracked token far below ATH, no alert gates fire; macro risk stays elevated

*Running today*
- price-alert hourly · github-monitor 09:00 UTC · token-movers 12:00 UTC · digest 14:00 UTC · heartbeat 08:00 UTC