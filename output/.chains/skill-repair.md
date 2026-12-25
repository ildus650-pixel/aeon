*skill-repair — REPAIR_DIAGNOSED_NO_FIX*
Target: price-alert
Root cause: OpenRouter free-tier quota exhaustion (1000 req/day shared across price-alert, digest, skill-repair, heartbeat). Skill code is working (quality_score=4), but the free-tier limit is being reached.
Fix: — (requires operator action: upgrade tier, reduce frequency, or switch to Haiku)
Issue: ISS-8