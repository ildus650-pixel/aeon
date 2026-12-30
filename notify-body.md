*skill-repair — REPAIR_BLOCKED*

Target: heartbeat (var explicitly set)

Root cause: blocked at PREFLIGHT cooldown — open PR #22 (`fix/skill-repair-heartbeat-2026-10-07`, opened 2026-10-07) already pending for heartbeat; per idempotency rule no second repair PR can open while one exists. Its fix (preflight guard for empty `RESEND_API_KEY` before Resend send) is already merged into `skills/heartbeat/SKILL.md`, so PR #22 is stale/superseded. Current heartbeat failures trace to ISS-11 OpenRouter free-tier quota exhaustion: 3 consecutive failures since 2026-12-29T19:12:20Z, success_rate 0.63, last_status failed.

Fix: none taken.

PR: https://github.com/ildus650-pixel/aeon/pull/22   Issue: ISS-11

Verify: close or merge PR #22, then re-dispatch `skill-repair` with `var=heartbeat` — or `var=dry-run:heartbeat` for a diagnostic-only pass that skips the cooldown.
