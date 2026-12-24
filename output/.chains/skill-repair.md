*skill-repair — REPAIR_BLOCKED*

**Target:** digest
**Reason:** Cooldown active. `digest` was diagnosed 4h ago (2026-12-23T20:43Z, exit `REPAIR_DIAGNOSED_NO_FIX`) — root cause was Z.AI gateway 529 overload (ISS-1, operator action required, not a skill-code defect) — and 3 open PRs (#10, #11, #13) already target this same error signature. Re-running with nothing changed would loop on the same diagnosis.
**Override:** delete the `digest` entry from `memory/state/skill-repair-history.json`, or re-dispatch with `var=dry-run:digest` for a diagnosis-only pass that bypasses the cooldown.