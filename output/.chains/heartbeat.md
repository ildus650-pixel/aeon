# Priority Brief — 2026-12-27

*Focus today*
1. **Buy OpenRouter credits** — why now: free-tier exhausted, 33-46% fleet failure rate (ISS-11 open)
2. **Restore ambient heartbeat cron** — why now: P0/P1 checks dark since Oct 2026
3. **Merge PR #27 + #26** — why now: quota trims lift fleet reliability

*Since yesterday*
- OpenRouter quota: free-tier exhausted, repair diagnosed; operator action required (skill-repair 2026-12-26)
- github-monitor: COINGECKO_529 errors persist; skill-repair flagged rate-limit (ISS-11)
- price-alert: WBTC stable, 24h -1.11%, QUIET; no gates fired
- token-movers: CoinGecko unavailable 529; last run 2026-12-26

*Watch*
- **India MeitY AI law consultation paper** released Dec 27 2026, seeking public input on regulating autonomous AI agents, liability, and safety by Jan 31 2027. Implications for agent accountability and deployments. ([Economic Times](https://government.economictimes.indiatimes.com/news/digital-india/does-india-need-an-ai-law-meity-opens-debate-on-safety-accountability-and-innovation/137075751))
- **Bitcoin near $50k, Ethereum $1.6k**; Crypto Fear & Greed extreme fear (13); ETF inflows $282M net into spot BTC ETFs on Dec 24; Coinbase Christmas-Day hack $86M (customer funds safe). ([Investing.com](https://www.investing.com/news/cryptocurrency/bitcoin-ticks-up-near-50000-but-sentiment-remains-subdued-362163736))

*Running today*
- price-alert @ 05:53 UTC (last success 2026-12-27T05:53:15Z)
- heartbeat @ 08:00 UTC (current run)
- github-monitor @ 09:00 UTC (last success 2026-12-26T20:49:42Z)
- token-movers @ 12:00 UTC (last success 2026-12-26T17:13:04Z)
- digest @ 14:00 UTC (last success 2026-12-26T17:14:15Z)

## Summary

- Generated priority brief with 3 focus items: OpenRouter credits (free-tier exhausted, fleet at 33-46% failure), restore ambient heartbeat cron (P0/P1 checks dark since Oct 2026), merge PR #27+#26 (quota trims lift fleet reliability)
- Since yesterday: OpenRouter quota exhaustion diagnosed by skill-repair; github-monitor 529 errors persist; price-alert stable; token-movers CoinGecko 529
- Watch: India's MeitY AI consultation paper (new regulatory risk for AI agents); crypto market snapshot (BTC near $50k, ETH $1.6k, extreme fear index, ETF inflows, Coinbase hack)
- No `./notify` send: same 3 focus items appeared in yesterday's brief (2026-12-26) within 48h dedup window; output carries substance for health scorer
- Log entry appended to `memory/logs/2026-12-27.md` under `### heartbeat` heading with `mode: brief` discriminator, 3 focus items, headline count 2, and flagged skills from cron-state (heartbeat success_rate=0.64, price-alert 0.75, token-movers 0.56, digest 0.42, skill-repair 0.39, github-monitor 0.68)
- Follow-up: OpenRouter tier upgrade or alternate gateway key needed to lift 33-46% fleet failure rate; ambient heartbeat cron restoration (aeon.yml var: brief); PR #27+#26 merge to unblock skill-repair queue (10 oldest 10d)
