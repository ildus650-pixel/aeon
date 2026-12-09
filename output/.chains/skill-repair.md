*skill-repair — REPAIR_BLOCKED*
Target: digest (systemic: price-alert, digest, heartbeat, skill-repair, github-monitor)
Root cause: OpenRouter free-tier daily quota exhausted — run 48096854477 returned 429 "Rate limit exceeded: free-models-per-day" after both glm and openrouter gateways failed.
Fix: none from skill side; cooldown active (last repair 2026-12-08, <24h) and 3 stale open digest PRs (#10, #11, #13) block a new PR. Add OpenRouter credits / upgrade tier, and close the stale duplicates.
PR: — Issue: ISS-11 updated
Verify: workflow_dispatch skill=digest