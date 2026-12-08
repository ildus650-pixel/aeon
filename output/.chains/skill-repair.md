*skill-repair — REPAIR_DIAGNOSED_NO_FIX*
Target: digest
Root cause: OpenRouter free-tier quota exhaustion (systemic — 1000 req/day shared across price-alert, digest, heartbeat, skill-repair, github-monitor)
Fix: Requires operator action — upgrade OpenRouter tier, add alternate gateway key (Anthropic, Grok, GLM), or reduce fleet frequency
Issue: ISS-11
Verify: workflow_dispatch skill=digest (after quota reset or upgrade)