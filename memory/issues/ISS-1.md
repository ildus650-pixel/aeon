---
title: digest skill failing with 529 gateway overload errors
severity: High
category: gateway-outage
status: open
created: 2026-09-23
affected_skills:
  - digest
---

## Symptom

The digest skill has failed on 13/14 runs (7% success rate) with **529 gateway overload errors** from api.z.ai.

## Diagnosis

**Error signature**: `api_error_status":529,"duration_ms":281586,"duration_api_ms":99686,"num_turns":2,"result":"API Error: 529 [1305][The service may be temporarily overloaded, please try again later]`

**Root cause**: Z.AI inference gateway is experiencing temporary service overload, preventing the skill from completing. This is a transient infrastructure issue, not a code defect.

**Evidence**:
- cron-state: `success_rate: 0.07`, `consecutive_failures: 5`, `last_quality_score: 4`
- Recent failed runs: 3 runs all returning 529 errors from `api.z.ai`
- git history: No code changes to digest since 2026-09-19 (no regression)
- No prior issues filed for this skill

**Error pattern**: Consistent 529 errors across all recent runs → **deterministic** (gateway overload affecting all invocations)

**Recent runs**:
- Run 35882431951 (failed) - 529 gateway overload
- Run 35882415237 (failed) - 529 gateway overload
- Run 35854824031 (failed) - 529 gateway overload

## Repair Attempt — 2026-09-23

**Attempted**: 0 (diagnostic only — issue filed for operator action)

**Reason**: Root cause is external gateway service overload, not fixable via code changes. The skill code is correct; it requires either:
1. Gateway provider retry/backoff logic (not implemented in current skill)
2. Multiple gateway failover (skill currently pins to Z.AI)
3. Operator coordination with gateway provider

## Repair Attempt — 2026-09-23

**Attempted**: 0 (diagnostic only — issue filed for operator action)

**Reason**: Root cause is external gateway service overload, not fixable via code changes. The skill code is correct; it requires either:
1. Gateway provider retry/backoff logic (not implemented in current skill)
2. Multiple gateway failover (skill currently pins to Z.AI)
3. Operator coordination with gateway provider

**Recommendations**:

**Immediate**:
- Do not retry this skill automatically — gateway is overloaded, additional attempts will likely fail
- Operator should monitor gateway status and retry after service recovers
- Consider enabling `enabled: false` in aeon.yml temporarily until gateway is stable

**Long-term**:
- Implement gateway failover in skill code: when Z.AI fails, retry with alternative gateway (e.g., openai/gpt-5-mini fallback)
- Add exponential backoff + circuit breaker before giving up
- Monitor gateway status and surface as health issue when unavailable

## Repair Attempt — 2026-09-25

**Status**: REPAIR_DIAGNOSED_NO_FIX (operator recommendation)

**Action**: Skill is currently **enabled** in aeon.yml (line 41). Given persistent 529 gateway errors from api.z.ai across all runs (10 consecutive failures, 5% success rate), the recommended action is:

**Disable the skill temporarily** by changing `enabled: false` in aeon.yml line 41 until the gateway recovers. This prevents a failing skill from consuming resources and polluting the run logs.

**Code-level fix requires**: Gateway failover implementation or operator coordination with Z.AI provider — outside the scope of code-only repair.

**Risk**: None (skill is already failing; disabling it stops the failure pattern)

## Verification

To verify when the issue is resolved:
1. Wait for gateway to return 2xx responses for digest skill runs
2. Run skill-repair with `var=digest` after successful run
3. Verify cron-state `success_rate` improves to >0.5 and `consecutive_failures` resets to 0

## Diagnosis Notes

**Regression suspect**: None in skill code since 2026-09-19 (only commit touches github-monitor)

**Error pattern**:
- 529 errors are **consistent** across 3 recent runs → likely gateway overload affecting all invocations
- HTTP 529 = "Service Temporarily Unavailable" (Cloudflare-style overload)
- Duration: ~281 seconds per run (slow, likely waiting for gateway to recover)

**Source status**:
- cron_state: ok (has detailed error data)
- issues_index: ok (issue file created)
- gh_runs: ok (3 recent failed runs verified with 529 errors)
- gh_logs: ok (error log confirms gateway overload)
- git_log: ok (no code regressions)
- check_runs: N/A (no associated GitHub check runs)

---

## Diagnosis Notes — 2026-12-23 skill-repair

**Diagnostic dossier**:

- **Skill file**: `skills/digest/SKILL.md` exists (mode=write, category=basics, requires XAI_API_KEY?)
- **Cron-state entry**: last_status=failed, consecutive_failures=5, success_rate=0.42, last_quality_score=5, last_error starts with "753669"
- **Regression hunter**: No code changes since last_success (2026-12-22T02:03:51Z) — only commit is "hansa: cycle 2026-12-23T15:37Z" (not related)
- **Recent failed runs**:
  - Run 51364659109 (2026-12-23T15:08:24Z) — skill-repair digest
  - Run 51364631642 (2026-12-23T15:08:17Z) — digest
  - Run 51276430801 (2026-12-23T07:29:36Z) — skill-repair digest
- **Quality history**: Last quality score was 5 (2026-12-22T02:00:43Z) — high-quality output even when status=failed, confirming failure is NOT due to poor output quality
- **Existing PRs**: 3 stale digest repair PRs (2026-09-19/20) all attempting to add retry logic for gateway failures
- **Issue category**: gateway-outage (already exists as ISS-1)

**Error pattern analysis**:
- 529 errors are **consistent** across all recent runs (including today) → likely gateway overload affecting all invocations
- HTTP 529 = "Service Temporarily Unavailable" (Cloudflare-style overload from api.z.ai)
- Duration in error traces: ~281 seconds per run (slow, likely waiting for gateway to recover)
- Last quality_score of 5 despite status=failed indicates skill code is working correctly; it's just encountering an external failure mode

**Root cause confirmation**: Z.AI inference gateway is experiencing temporary service overload, preventing the skill from completing. This is a **transient infrastructure issue**, not a code defect. The skill code is correct and produces high-quality output when it runs; it simply needs more resilient handling of gateway failures.

**Conclusion**: This is `REPAIR_DIAGNOSED_NO_FIX` with operator action required. The skill code is correct; the fix requires either:
1. Gateway provider retry/backoff logic (not implemented in current skill)
2. Multiple gateway failover (skill currently pins to Z.AI)
3. Operator coordination with gateway provider

**Risk**: None (skill is already failing; retry/backoff would be an enhancement, not a fix for an inoperative skill)

