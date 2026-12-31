Priority Brief — 2026-12-31

*Focus today*
1. **Fix gateway quota exhaustion** — why now: OpenRouter free tier at 0 since early Oct; 10 repair PRs open, several skills now failing; purchase lifts 50→1000 req/day and restores fleet reliability
2. **Merge quota-trimming PRs** (#26 token-movers, #27 price-alert) — why now: each trims a skill's daily budget by ~50%; PRs have been open 10+ days, both reviewed and ready to merge
3. **Fix github-monitor PR query** (read:org scope error) — why now: 2 PRs in review queue blocked, queue growing; working GraphQL query documented in [gh-cli-scope-workaround.md](memory/topics/gh-cli-scope-workaround.md)

*Since yesterday*
- No OpenRouter credits purchased — gateway quota exhausted since early Oct
- 10 skill-repair PRs still open (oldest 10d)
- Multiple skills now failing: github-monitor (cf=3), token-movers (cf=2), digest (cf=2), skill-repair (cf=1), price-alert (cf=3), heartbeat (cf=1)
- 6 health issues open for these skills on GitHub

*Running today*
- heartbeat at 08:00 UTC
- digest at 14:00 UTC
- token-movers at 12:00 UTC
- price-alert hourly
- github-monitor at 09:00 UTC
- skill-repair reactive trigger

**Note:** WebSearch/WebFetch unavailable due to api.z.ai gateway overload (529 errors). No headlines added.

🔗 https://github.com/aeonframework/aeon/pulse