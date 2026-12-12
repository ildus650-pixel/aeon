# GitHub Monitor — 2026-12-12

**View: monitor** (var="") — `aeonfun/aeon` scanned, **0 items need action**, no notification sent.

## Findings

**PRs** (3 open):
- `aeonfun/aeon#1443` and `#1444` — both **drafts**, updated today within hours → dropped (drafts alert only if stale >7d). Titles around `verify-secret-egress` path handling and secret-value tracking.
- `aeonfun/aeon#1439` — non-draft `verify-secret-egress: track a secret staged through a file or aliased across lines`, updated 2026-12-11 16:38Z (~17h ago). GraphQL confirms `reviewDecision: CHANGES_REQUESTED`, `mergeable: MERGEABLE`, all checks green (`gate`, `test`, GitGuardian SUCCESS; `Proof` SKIPPED). No tier match: not failing CI, not >48h idle, reviewer actively requested changes → no alert rule fires. https://github.com/aeonfun/aeon/pull/1439

**Issues:** none open.

**Releases:** latest is `v0.1.1` (2026-12-01), then `v0.1.0` (2026-07-09) — both outside the 25h window.

**Tier counts:** ACT_NOW=0 REVIEW=0 INFO=0
**Sources:** `aeonfun/aeon=ok`

Note: the minimal `gh pr list` field set plus a narrow GraphQL query worked around the known `read:org` scope error (token has `repo`+`workflow` only) — CI/merge state for #1439 was recovered cleanly.

## Summary

- **Did:** Ran the `monitor` view over the watched repo (`aeonfun/aeon`) — collected 3 open PRs, 0 open issues, 2 releases; classified against ACT NOW / REVIEW / INFO tiers with GraphQL recovery for PR #1439.
- **Files modified:** `memory/logs/2026-12-12.md` — appended the `### github-monitor` run entry (`GITHUB_MONITOR_OK repos=1`).
- **Files created:** none in-repo (temp GraphQL payload written to `/tmp`).
- **Follow-up actions needed:** none. Silence is correct — two draft PRs (#1443, #1444) were updated today and may warrant a look once marked ready, and #1439 needs author action on the requested changes, but neither meets an alert tier today.
