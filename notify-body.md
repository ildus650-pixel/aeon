*skill-repair — REPAIR_DIAGNOSED_NO_FIX*
Target: digest (5 consecutive failures, success_rate 0.41)
Root cause: OpenRouter free-tier quota exhausted (1000 req/day shared across 5 skills)
Fix: Requires operator action — upgrade OpenRouter tier, add alternate gateway key, or reduce fleet frequency (ISS-11)
Verify: workflow_dispatch skill=digest
