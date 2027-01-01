⚠️ skill-repair — REPAIR_BLOCKED

*skill-repair — REPAIR_BLOCKED*
Target: price-alert
Root cause: OpenRouter free-tier quota exhaustion — upstream infrastructure limitation, not code defect
Status: Cooldown active (last repair: 2026-12-31T17:12:00Z, REPAIR_DIAGNOSED_NO_FIX)
Fix: Requires operator action — upgrade OpenRouter tier, add alternate gateway key, reduce frequency (PR #27), or switch to Haiku
Multiple stale PRs: 6 open PRs remain (fix/skill-repair-price-alert-* from Sept-Oct)
Verify: Run `gh issue view ISS-8` and `gh issue view ISS-11` for diagnosis context