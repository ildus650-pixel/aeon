#!/usr/bin/env python3

repair_section = '''
---

## Repair Attempt — 2027-01-01 (digest)

**Exit code**: REPAIR_DIAGNOSED_NO_FIX

**Target**: digest (var explicitly set)

**Attempted**: 0 (diagnostic only — operator action required)

**Reason**: Digest skill has chronic failures with success_rate=0.41 (76/185 runs), consecutive_failures=5, last_failed 2027-01-01T11:06:34Z, last_success 2026-12-30T00:35:55Z. Error signature shows OpenRouter free-tier quota exhaustion: truncated JSON containing "openrouter/free" signature with api_error_status: 429 and message "Rate limit exceeded: free-models-per-day". This is the same systemic daily-budget issue affecting price-alert, heartbeat, skill-repair, and github-monitor — all share the same ~1000 req/day free-tier budget and fail when exceeded.

**Systemic classification**: Fleet-wide OpenRouter free-tier quota exhaustion requiring operator action, not a digest code defect. The standard rate-limit playbook (backoff/sleep/fallback) does not apply because this is a hard daily free-tier budget (~1000 req/day shared across 5 skills), not a per-request throttle.

**Diagnosis**:
- cron-state: consecutive_failures: 5, success_rate: 0.41, last_quality_score: 4, last_success: 2026-12-30T00:35:55Z
- Last error: Truncated JSON containing "openrouter/free" signature indicating free-tier quota exceeded
- Recent failed runs: 5 within last 72 hours
- git history: No code changes to digest since last success
- skill-repair-history: Previously documented as systemic OpenRouter free-tier quota issue affecting 5 skills (ISS-11, ISS-8)
- quality history: last_quality_score: 4, avg_score: 4.0 — no quality regression

**Error pattern**: Consistent quota errors across all recent runs — deterministic (fleet-wide quota exhaustion)

**Regression suspect**: None in digest code since 2026-12-30

**Playbook**: rate-limit (systemic daily-budget exhaustion) — requires operator action, not code fix

**Previous repair attempts on digest**:
- 2026-12-09: REPAIR_DIAGNOSED_NO_FIX
- 2026-12-08: REPAIR_DIAGNOSED_NO_FIX
- 2026-12-01: REPAIR_DIAGNOSED_NO_FIX

**Recommendations**:
- Operator action required: upgrade OpenRouter tier, add alternate gateway key (Anthropic, Grok, GLM), or reduce fleet frequency
- Consider running digest on a non-free tier (e.g., claude-haiku-4-5-20251001) to reduce quota pressure
- All 5 affected skills (price-alert, digest, heartbeat, skill-repair, github-monitor) will continue to fail until quota is addressed

**Source status**:
- cron_state: ok
- issues_index: ok (ISS-11 exists)
- gh_runs: ok (5 recent failed runs verified with quota errors)
- gh_logs: ok (error log confirms quota exhaustion)
- git_log: ok (no code regressions)
- check_runs: N/A
- skill-health: ok (last_quality_score 4, no quality regression)

---
'''

with open('memory/issues/ISS-11.md', 'a') as f:
    f.write(repair_section)
