ℹ️ Priority Brief — 2026-12-05

*Priority Brief — 2026-12-05*

*Focus today*
1. Buy OpenRouter credits — free tier exhausted; fleet at 33–46% success across 5+ skills — one purchase lifts 50→1000 req/day
2. Merge PR #27 + #26 — price-alert 2-hourly quota trim + token-movers rate-limit cut; both stale 23–33 days
3. Add XAI_API_KEY repo secret — missing; xAI Responses API returns http-400 on every run

*Since yesterday*
- ISS-9 opened: health: token-movers (12-05 01:25 UTC) — token-movers at 54% success rate; skill-repair reactive pending
- ISS-7 opened: health: price-alert (12-04 18:37 UTC) — consecutive failure; price-alert silent today despite WBTC −16.99% 24h
- ISS-16 opened: health: github-monitor (12-04 09:58 UTC) — read:org scope error broke GraphQL PR query; working shape documented in memory/topics/gh-cli-scope-workaround.md
- ISS-8 opened: health: digest (12-04 09:56 UTC) — digest at 44%; today's digest ran RSS-only (WebSearch free-models-per-day cap)
- heartbeat scheduled as var: "brief" — 08:00 cron runs the priority brief; ambient P0/P1 status page not regenerated on scheduled runs

*Watch*
- Bitcoin below $50K on quantum/AI security fears — down ~15% over 48h, 9th straight weekly loss; WBTC −16.99% 24h (~$44.4K today) and price-alert fired nothing (ATH-focused gates only). Sources: [CoinDesk](https://www.coindesk.com/markets/2026/12/04/bitcoin-extends-decline-tests-usd50-000-amid-ai-stock-selloff-quantum-resistant-tokens-rally) · [CNBC](https://www.cnbc.com/2026/12/04/bitcoin-price-today-quantum-fears.html) · [Reuters](https://www.investing.com/news/stock-market-news/fear-ai-could-break-encryption-sends-investors-chasing-quantumsafe-assets-5066152) · [AP News](https://apnews.com/article/cryptocurrency-bitcoin-coinbase-27811f66e81c3ed966f9b9dcf3a27bcd). Implication: review price-alert gates while tape is this volatile.

*Running today*
- price-alert @ hourly UTC · github-monitor @ 09:00 UTC · token-movers @ 12:00 UTC · digest @ 14:00 UTC