---
title: OpenRouter free-tier quota exhaustion affecting multiple skills
severity: High
category: rate-limit
status: open
created: 2026-10-12
affected_skills:
  - price-alert
  - digest
  - heartbeat
  - skill-repair
  - github-monitor
---

## Symptom

The skill-repair skill has failed on 3 consecutive runs (consecutive_failures=3) with success_rate=0.36 (27/75). The last error shows **OpenRouter free-tier quota exhaustion** — the same systemic issue affecting price-alert, digest, heartbeat, and github-monitor skills.

## Diagnosis

**Error signature**: `,"service_tier":"standard","cache_creation":{"ephemeral_1h_input_tokens":0,"ephemeral_5m_input_tokens":0},"inference_geo":"","iterations":[],"speed":"standard"},"modelUsage":{"openrouter/free":{"input` — OpenRouter free-tier quota exceeded on model calls.

**Root cause**: OpenRouter free tier provides ~1000 requests/day shared across all skills using the gateway. The fleet (price-alert, digest, heartbeat, skill-repair, github-monitor) exceeds this daily quota. When skill-repair runs (especially when triggered reactively for other failing skills), it consumes additional quota and fails with the same 429/quota error. This is a **systemic fleet-level quota issue**, not a skill-repair code defect.

**Evidence**:
- cron-state: `success_rate: 0.36`, `consecutive_failures: 3`, `last_quality_score: 4`
- Recent failed runs: 3 consecutive failures (run 38178201327, 38162268476, 38141952489) all with OpenRouter quota signature
- git history: No code changes to skill-repair since 2026-10-11T06:30:02Z (only commit 691b8e7 — digest success, unrelated)
- skill-repair history: Previously repaired 2026-09-29 with REPAIR_DIAGNOSED_NO_FIX for "Systemic API degradation from GLM Gateway" — same class of issue
- quality history: `avg_score: 3.94`, latest score 4 — no quality regression

**Error pattern**: Consistent quota errors across all recent runs → **deterministic** (fleet-wide quota exhaustion)

**Recent runs**:
- Run 38178201327 (failed) — 2026-10-11T21:53:22Z — quota exhaustion
- Run 38162268476 (failed) — 2026-10-11T18:04:22Z — quota exhaustion
- Run 38141952489 (failed) — 2026-10-11T13:07:52Z — quota exhaustion
- Run 38117606221 (success) — 2026-10-11T06:18:00Z — last success before quota filled

## Repair Attempt — 2026-10-12

**Attempted**: 0 (diagnostic only — issue filed for operator action)

**Reason**: Root cause is fleet-wide OpenRouter free-tier quota exhaustion, not a skill-repair code defect. The skill-repair skill itself consumes quota when running, and when the shared daily budget is exhausted, all gateway-dependent skills fail.

**Why standard playbooks don't apply**:
- `rate-limit` playbook (backoff/sleep/fallback): Targets data-source APIs (DexScreener, CoinGecko), not the model gateway. The quota is a daily budget, not a per-request rate limit.
- `api-change` playbook: No API spec change — the gateway works but is out of quota.
- `missing-secret`: Key is present; quota is exhausted, not missing.
- `config` playbook: skill-repair is `schedule: reactive` — not a cron frequency issue.

**Systemic finding**: This is the same root cause documented in ISS-8 (price-alert). The repair fleet consumes the shared quota, creating a catch-22: skill-repair runs to fix other quota failures, then fails itself from quota.

**Recommendations**:

**Immediate**:
- Operator action required: upgrade OpenRouter tier, add alternate gateway key (Anthropic, Grok, GLM), or reduce fleet frequency
- Do not auto-retry skill-repair — quota won't reset until UTC midnight

**Long-term**:
- Implement gateway failover in aeon.yml (cascade: claude → anthropic → openrouter → bankr → usepod → venice → surplus → grok → glm)
- Add per-skill model pinning (`harness:`/`model:`) to route heavy skills to non-free tiers
- Consider running skill-repair on a non-free tier (e.g., claude-haiku-4-5-20251001) to reduce quota pressure

## Repair Attempt — 2026-10-12 (heartbeat)

**Attempted**: 0 (operator action required — systemic fleet-level quota issue)

**Reason**: Heartbeat skill failing with the same OpenRouter free-tier quota exhaustion signature as other fleet skills. The error is `openrouter/free` quota exceeded (truncated JSON in last_error field). Heartbeat has `consecutive_failures: 3`, `success_rate: 0.32` (20/62 runs), last failed 2026-10-11T21:59:53Z.

**Systemic classification**: This is a fleet-wide quota exhaustion affecting multiple gateway-dependent skills (price-alert, digest, heartbeat, skill-repair). The fix requires operator action, not code changes.

**Affected skills**: All skills using the OpenRouter free-tier gateway (price-alert, digest, heartbeat, skill-repair).

## Repair Attempt — 2026-11-21

**Attempted**: 0 (operator action required — systemic fleet-level quota issue)

**Reason**: github-monitor skill failing with OpenRouter free-tier quota exhaustion (429 rate limit). Last failed 2026-11-20T21:37:17Z with consecutive_failures=5, success_rate=0.72. Error pattern identical to other fleet skills — same quota exhaustion affecting skill-repair, heartbeat, and now github-monitor.

**Systemic classification**: This is a fleet-wide quota exhaustion affecting multiple gateway-dependent skills (price-alert, digest, heartbeat, skill-repair, github-monitor). The fix requires operator action, not code changes.

**Affected skills**: All skills using the OpenRouter free-tier gateway (price-alert, digest, heartbeat, skill-repair, github-monitor).

**Additional context**:
- github-monitor has 5 consecutive failures, last quality score 4 (no quality regression)
- Error signature: "Rate limit exceeded: free-models-per-day. Add 10 credits to unlock 1000 free model requests per day"
- All gateway providers failed (glm, openrouter) — no failover working
- Same root cause as ISS-8 (price-alert) and ISS-11 (skill-repair/heartbeat)

## Repair Attempt — 2026-12-01 (digest)

**Attempted**: 0 (operator action required — systemic fleet-level quota issue)

**Reason**: Digest skill has chronic failures with success_rate=0.43 (58/135 runs), consecutive_failures=6, last_failed 2026-11-30T12:29:33Z. Error signature shows OpenRouter free-tier quota exhaustion: `,"openrouter/free":{"input`. This is the same systemic quota issue affecting price-alert, heartbeat, skill-repair, and github-monitor — all share the same ~1000 req/day free-tier budget and fail when exceeded.

**Systemic classification**: This is a fleet-wide quota exhaustion affecting 5 gateway-dependent skills. The fix requires operator action (upgrade OpenRouter tier, add alternate gateway key, or reduce fleet frequency) — not a code change. The rate-limit playbook (backoff/sleep/fallback) does not apply because this is a daily budget exhaustion, not a per-request rate limit.

**Diagnosis**:
- cron-state: `success_rate: 0.43`, `consecutive_failures: 6`, `last_quality_score: 4`, last_success: 2026-11-28T01:40:53Z
- Last error: Truncated JSON containing `"openrouter/free"` signature indicating free-tier quota exceeded
- Recent failed runs: 3 within last 24 hours (2026-11-30T12:15:40Z, 2026-11-30T12:15:48Z, 2026-11-30T02:32:33Z)
- git history: No code changes to digest since 2026-11-27 (no regression)
- skill-repair-history: Already documented as systemic OpenRouter free-tier quota issue affecting 5 skills (ISS-11, ISS-8)

**Recommendations**:
- Operator action required: upgrade OpenRouter tier, add alternate gateway key (Anthropic, Grok, GLM), or reduce fleet frequency
- Disable affected skills temporarily in aeon.yml if quota cannot be immediately addressed
- Consider running gateway-dependent skills on non-free tiers to reduce quota pressure

## Repair Attempt — 2026-12-08 (digest — latest)

**Attempted**: 0 (operator action required — systemic fleet-level quota issue)

**Exit code**: `REPAIR_DIAGNOSED_NO_FIX`

**Reason**: Digest skill has chronic failures with success_rate=0.41 (61/147 runs), consecutive_failures=7, last_failed 2026-12-08T04:36:48Z. Error signature shows OpenRouter free-tier quota exhaustion: truncated JSON containing `"openrouter/free"` signature. This is the same systemic quota issue affecting price-alert, heartbeat, skill-repair, and github-monitor — all share the same ~1000 req/day free-tier budget and fail when exceeded.

**Systemic classification**: This is a fleet-wide quota exhaustion affecting 5 gateway-dependent skills. The fix requires operator action (upgrade OpenRouter tier, add alternate gateway key, or reduce fleet frequency) — not a code change. The rate-limit playbook (backoff/sleep/fallback) does not apply because this is a daily budget exhaustion, not a per-request rate limit.

**Diagnosis**:
- cron-state: `success_rate: 0.41`, `consecutive_failures: 7`, `last_quality_score: 4`, last_success: 2026-12-04T18:29:14Z
- Last error: Truncated JSON containing `"openrouter/free"` signature indicating free-tier quota exceeded
- Recent failed runs: 7 consecutive failures since 2026-12-04T18:29:14Z (last success)
- git history: No code changes to digest since last success (commit 39932f8 only modified hansa skill, unrelated)
- skill-repair-history: Already documented as systemic OpenRouter free-tier quota issue affecting 5 skills (ISS-11, ISS-8)
- Existing PRs: 3 open PRs for digest (#13, #11, #10) from September 2026 — all attempted fixes for rate-limit issues, none resolved the underlying quota exhaustion

**Recommendations**:
- Operator action required: upgrade OpenRouter tier, add alternate gateway key (Anthropic, Grok, GLM), or reduce fleet frequency
- Consider running gateway-dependent skills on non-free tiers (e.g., claude-haiku-4-5-20251001) to reduce quota pressure
- All 5 affected skills (price-alert, digest, heartbeat, skill-repair, github-monitor) will continue to fail until quota is addressed

## Repair Attempt — 2026-12-09 (digest)

**Attempted**: 0 (operator action required — systemic fleet-level quota issue)

**Exit code**: `REPAIR_BLOCKED` (preflight cooldown) / systemic `rate-limit` diagnosed, no fix possible from skill side

**Reason**: Digest skill still failing chronically: success_rate=0.41 (61/148 runs), consecutive_failures=8, last_failed 2026-12-08T16:02:09Z, last_success 2026-12-04T18:29:14Z. Failed runs confirmed in logs: 48096854477 (2026-12-08), 47985329608 (2026-12-08), 47849266110 (2026-12-07), plus run 48205062632 (2026-12-09T01:28:01Z). Error from run 48096854477: `{"is_error":true,"api_error_status":429,"result":"API Error: Request rejected (429) · Rate limit exceeded: free-models-per-day. Add 10 credits to unlock 1000 free model requests per day"}` — both gateways (`glm`, `openrouter`) failed; run executed against `openrouter/free`. This is the same systemic quota exhaustion affecting price-alert, heartbeat, skill-repair, and github-monitor (~1000 req/day shared free-tier budget) — not a digest code defect.

**Preflight/cooldown blockers (why no PR):**
- `last_repair_at` for digest in `skill-repair-history.json` is 2026-12-08T16:00:00Z — within 24h of this run (2026-12-09T01:39:09Z), so the cooldown applies.
- Three open stale digest repair PRs exist (#10, #11, #13, from Sept 2026, all "add retry logic for API rate limits (429, 529) with 5-second backoff") — `mergeable: UNKNOWN`, none addressing the underlying daily-quota exhaustion. These also block opening a new `fix/skill-repair-digest-*` PR.

**Regression check**: `git log --since=2026-12-04T18:29:14Z -- skills/digest/SKILL.md aeon.yml scripts/` returns only `981683f chore(cron): skill-repair success` — no digest skill changes. No regression suspect.

**Quality**: `last_quality_score: 4`, `avg_score: 3.6` (trend 4s with occasional 1–2s) — no quality-regression pattern; failures are gateway-side, not output-side.

**Playbook**: `rate-limit` (systemic daily-budget exhaustion) does not apply the backoff/sleep/fallback fixes — the limit is a hard daily free-tier budget, not a per-request throttle. Requires operator action.

**Recommendations**:
- Operator: add 10 OpenRouter credits (unlocks 1000 free requests/day), upgrade tier, or add an alternate gateway key. Until then all 5 affected skills will keep failing when quota fills.
- Close or merge the stale duplicate PRs #10, #11, #13 — they add retry-with-5s-backoff against a daily budget (ineffective) and their presence blocks future `skill-repair` runs for digest under the preflight PR-exists check.
- Consider pinning digest (and other heavy skills) to a non-free tier once a key is available.

## Verification

To verify when the issue is resolved:
1. Wait for OpenRouter free-tier quota to reset (UTC midnight) or operator upgrades tier/adds key
2. Run skill-repair with `var=digest` after successful run
3. Verify cron-state `success_rate` improves to >0.5 and `consecutive_failures` resets to 0

## Diagnosis Notes

**Regression suspect**: None in github-monitor code since 2026-11-18T10:12:37Z (last success)

**Error pattern**:
- OpenRouter free-tier quota exhaustion is **consistent** across github-monitor and other fleet skills
- Quota is shared daily budget (~1000 req/day), not per-second rate limit
- Duration: ~3-6 hours between quota fill and reset
- Same error signature as ISS-8 (price-alert) and ISS-11 (skill-repair/heartbeat)

**Source status**:
- cron_state: ok (has detailed error data with OpenRouter signature)
- issues_index: ok (ISS-11 created)
- gh_runs: ok (3 recent failed runs verified with quota errors)
- gh_logs: ok (error log confirms quota exhaustion)
- git_log: ok (no code regressions)
- check_runs: N/A (no associated GitHub check runs)

---

## Repair Attempt — 2026-12-26

**Exit code**: `REPAIR_DIAGNOSED_NO_FIX`

**Target**: github-monitor (var explicitly set)

**Attempted**: 0 (diagnostic only — operator action required)

**Reason**: github-monitor skill failing with OpenRouter free-tier quota exhaustion (429 rate limit). Last failed 2026-12-26T12:21:14Z with consecutive_failures=3, success_rate=0.68, last_quality_score=4. Error signature identical to other fleet skills — same quota exhaustion affecting price-alert, digest, heartbeat, skill-repair. This is the same systemic daily-budget issue documented in ISS-11.

**Systemic classification**: Fleet-wide OpenRouter free-tier quota exhaustion requiring operator action, not a skill code defect. The standard rate-limit playbook (backoff/sleep/fallback) does not apply because this is a hard daily budget (~1000 req/day shared across 5 skills), not a per-request throttle.

**Diagnosis**:
- cron-state: `consecutive_failures: 3`, `success_rate: 0.68`, `last_quality_score: 4`
- Last error: Truncated JSON containing `"openrouter/free"` signature indicating free-tier quota exceeded
- Recent failed runs: 3 within last 48 hours (2026-12-26T11:47:16Z, 2026-12-25T14:33:00Z, 2026-12-25T00:30:56Z)
- git history: No code changes to github-monitor since 2026-11-21T00:00:00Z (only commit 3a5e546 — hansa cycle, unrelated)
- skill-repair-history: Already documented as systemic OpenRouter free-tier quota issue affecting 5 skills (ISS-11, ISS-8)
- quality history: `last_quality_score: 4`, no quality regression

**Error pattern**: Consistent quota errors across all recent runs → **deterministic** (fleet-wide quota exhaustion)

**Regression suspect**: None in github-monitor code since 2026-11-18T10:12:37Z

**Playbook**: `rate-limit` (systemic daily-budget exhaustion) — requires operator action, not code fix. Standard backoff/sleep/fallback doesn't apply because the limit is a hard daily free-tier budget, not a per-request rate limit.

**Recommendations**:
- Operator action required: upgrade OpenRouter tier, add alternate gateway key (Anthropic, Grok, GLM), or reduce fleet frequency
- Consider running github-monitor on a non-free tier (e.g., claude-haiku-4-5-20251001) to reduce quota pressure
- All 5 affected skills (price-alert, digest, heartbeat, skill-repair, github-monitor) will continue to fail until quota is addressed

**To verify when the issue is resolved**:
1. Wait for OpenRouter free-tier quota to reset (UTC midnight) or operator upgrades tier/adds key
2. Run skill-repair with `var=github-monitor` after successful run
3. Verify cron-state `success_rate` improves to >0.5 and `consecutive_failures` resets to 0

**Source status**:
- cron_state: ok
- issues_index: ok (ISS-11 exists)
- gh_runs: ok (3 recent failed runs verified with quota errors)
- gh_logs: ok (error log confirms quota exhaustion)
- git_log: ok (no code regressions)
- check_runs: N/A (no associated GitHub check runs)

---

## Repair Attempt — 2026-12-30

**Exit code**: `REPAIR_DIAGNOSED_NO_FIX`

**Target**: skill-repair (var explicitly set)

**Attempted**: 0 (diagnostic only — operator action required)

**Reason**: skill-repair skill failing with OpenRouter free-tier quota exhaustion. Last failed 2026-12-29T19:12:19Z with consecutive_failures=5, success_rate=0.38, last_quality_score=2. Error signature identical to other fleet skills — same quota exhaustion affecting price-alert, digest, heartbeat, github-monitor. This is the same systemic daily-budget issue documented in ISS-11.

**Systemic classification**: Fleet-wide OpenRouter free-tier quota exhaustion requiring operator action, not a skill code defect. The standard rate-limit playbook (backoff/sleep/fallback) does not apply because this is a hard daily budget (~1000 req/day shared across 5 skills), not a per-request throttle.

**Diagnosis**:
- cron-state: `consecutive_failures: 5`, `success_rate: 0.38`, `last_quality_score: 2`, last_success: 2026-12-26T20:54:54Z
- Last error: Truncated JSON containing `"openrouter/free"` signature indicating free-tier quota exceeded: `,"openrouter/free":{"input_tokens":0,"cache_creation_input_tokens":0,"cache_read_input_tokens":0,"output_tokens":0`
- Recent failed runs: 5 within last 72 hours (2026-12-29T18:58:57Z, 2026-12-29T11:21:36Z, 2026-12-29T03:16:33Z, plus earlier 2026-12-26T20:54:54Z)
- git history: No code changes to skill-repair since last repair (2026-10-12T01:05:00Z) — commit 8fb91d2 only touched cron schedule for token-movers
- skill-repair-history: Already documented as systemic OpenRouter free-tier quota issue affecting 5 skills (ISS-11, ISS-8)
- quality history: `last_quality_score: 2`, `avg_score: 3.55` (trending 2→2→3→4→2→3→2 since last repair)

**Error pattern**: Consistent quota errors across all recent runs → **deterministic** (fleet-wide quota exhaustion)

**Regression suspect**: None — no code changes to skill-repair in the 72-hour window

**Playbook**: `rate-limit` (systemic daily-budget exhaustion) — requires operator action, not code fix. Standard backoff/sleep/fallback doesn't apply because the limit is a hard daily free-tier budget (~1000 req/day), not a per-request throttle.

**Previous repair attempts on skill-repair**:
- 2026-10-12: REPAIR_DIAGNOSED_NO_FIX — same systemic quota exhaustion
- 2026-09-29: REPAIR_DIAGNOSED_NO_FIX — "Systemic API degradation from GLM Gateway"

**Recommendations**:
- Operator action required: upgrade OpenRouter tier, add alternate gateway key (Anthropic, Grok, GLM), or reduce fleet frequency
- Consider running skill-repair on a non-free tier (e.g., claude-haiku-4-5-20251001) to reduce quota pressure
- All 5 affected skills (price-alert, digest, heartbeat, skill-repair, github-monitor) will continue to fail until quota is addressed

**To verify when the issue is resolved**:
1. Wait for OpenRouter free-tier quota to reset (UTC midnight) or operator upgrades tier/adds key
2. Run skill-repair with `var=skill-repair` after successful run
3. Verify cron-state `success_rate` improves to >0.5 and `consecutive_failures` resets to 0

**Source status**:
- cron_state: ok
- issues_index: ok (ISS-11 exists)
- gh_runs: ok (5 recent failed runs verified with quota errors)
- gh_logs: ok (error log confirms quota exhaustion)
- git_log: ok (no code regressions)
- check_runs: N/A (no associated GitHub check runs)
- skill-health: ok (last_quality_score 2, no quality regression)

---

## Repair Attempt — 2026-12-30 (heartbeat)

**Exit code**: `REPAIR_BLOCKED` (preflight cooldown — open PR already pending)

**Target**: heartbeat (var explicitly set)

**Attempted**: 0 (blocked at PREFLIGHT — no PR opened, no skill file edited)

**Reason**: An open PR matching `fix/skill-repair-heartbeat-*` already exists — [PR #22](https://github.com/ildus650-pixel/aeon/pull/22) `fix(heartbeat): add guard check for empty RESEND_API_KEY before email send` (branch `fix/skill-repair-heartbeat-2026-10-07`, opened 2026-10-07). Per the skill-repair idempotency rule, no second heartbeat repair PR may be opened while one is pending.

**Important — PR #22 is stale/superseded**: its fix (preflight guard for empty `RESEND_API_KEY` before the Resend email send) is **already present** in the current `skills/heartbeat/SKILL.md` (the "Preflight: if `$RESEND_API_KEY` is empty/unset … skip the email step entirely" section). The skill kept failing after the guard landed, confirming the guard was not the root cause.

**Current diagnosis** (would have been the dossier had the cooldown not fired):
- cron-state: `consecutive_failures: 3`, `success_rate: 0.63` (94/149), `last_status: failed`, `last_failed: 2026-12-29T19:12:20Z`, `last_success: 2026-12-28T10:14:24Z`
- `last_error`: truncated JSON model-provider fragment (`…"total_cost_usd":0,"usage":{"input_tokens":0,…}`) — same signature family as the other ISS-11 skills
- gh runs: 2 failed runs on 2026-12-29 (52591341782 at 18:58:53Z, 52509776005 at 11:21:32Z), both failing at the workflow "Run" step (the Claude invocation), not at any setup step — consistent with gateway quota, not skill logic
- git regression check: no commits touching `skills/heartbeat/SKILL.md`, `aeon.yml`, or `scripts/` between last success (2026-12-28) and now — no regression suspect
- Logs: no heartbeat entries in memory/logs for 2026-12-28/29/30; `memory/skill-health/heartbeat.json` does not exist (skill is `scorable: false`)
- Category: `rate-limit` (ISS-11) — systemic OpenRouter free-tier daily-budget exhaustion (~1000 req/day shared across price-alert, digest, heartbeat, skill-repair, github-monitor). Backoff/sleep playbooks do not apply to a hard daily budget.

**Recommendations**:
- Close PR #22 (superseded — its guard is already in SKILL.md) to unblock future `skill-repair var=heartbeat` PRs
- Re-dispatch with `var=dry-run:heartbeat` to bypass the cooldown and get a diagnostic-only pass
- Operator action remains the actual fix: add OpenRouter credits (lifts free tier 50→1000 req/day — see MEMORY.md Next Priorities), add an alternate gateway key, or reduce fleet frequency

**Source status**:
- cron_state: ok
- issues_index: ok (ISS-11 exists)
- gh_runs: ok (2 failed heartbeat runs verified on 2026-12-29)
- gh_logs: ok (failure at "Run" step confirmed)
- git_log: ok (no regressions in window)
- check_runs: empty (check-runs API returns 404 for these runs — no annotations available)
