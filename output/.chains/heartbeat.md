*Priority Brief — 2026-12-15*

*Focus today*

1. Buy OpenRouter credits (fleet still on 50/day free tier; digest 42%, skill-repair 40% lifetime success) — why now: root cause of 33-46% fleet-wide failures persists despite previous briefs
2. Merge PRs 26 and 27 (quota trims for price-alert and token-movers; dependabot #29–#33 aging 10+ days) — why now: stale PRs blocking quota optimization
3. Fix github-monitor PR query (gh pr list --json fails on read:org scope; working GraphQL shape documented in gh-cli-scope-workaround.md) — why now: chronic error costing PR tier repeatedly

*Since yesterday*

- quota trims: PRs 26 (token-movers) and 27 (price-alert) still open since Oct 10/13
- digest success: 42% lifetime rate (last_failed 2026-12-08T16:02:09Z)
- skill-repair success: 40% lifetime rate (never recovered)
- xAI Responses API: returns http-400 (XAI_API_KEY present but unusable)

*Running today*

- token-movers at 12:00 UTC
- digest at 14:00 UTC
- price-alert at hourly intervals
- github-monitor at 09:00 UTC
- skill-repair (reactive)