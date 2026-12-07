Priority Brief — 2026-12-07

Focus today
1. Buy OpenRouter credits — root cause of 33-46% fleet success rates across multiple skills (ISS-8/ISS-11)
2. Merge PR #27 + #26 — quota trims for price-alert and token-movers to ease gateway exhaustion
3. Fix github-monitor PR query (ISS-16) — recover PR tier after read:org scope errors on 2026-09-24 and 2026-10-16

Since yesterday
- heartbeat: 2 consecutive failures, 61% success rate; priority brief branch broken on email when RESEND_API_KEY missing (ISS-23)
- token-movers: 53% success rate, 54 failures, 3 open health issues (ISS-9, ISS-28)
- github-monitor: 3 consecutive failures, 68% success rate, 3 open health issues (ISS-16)
- digest: 5 consecutive failures, 42% success rate (ISS-8)
- skill-repair: 2 consecutive failures, 38% success rate, 2 open health issues (ISS-12)
- price-alert: 1 consecutive failure, 73% success rate, 1 open health issue (ISS-7)
- 5 skill-repair PRs open: mostly quota fixes for price-alert/token-movers (PRs 24-27)

Running today
- skill-repair at 07:00 UTC (reactive trigger)