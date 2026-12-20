## GitHub Monitor Token Scope Issue

The monitor view encountered API failures due to insufficient token permissions:

### Errors
- **PRs**: 403 Forbidden (GraphQL requires `read:org` scope)
- **Releases**: 403 Forbidden (REST API restrictions)

### Required Scopes
- `repo` (✓ has)
- `workflow` (✓ has)
- `read:org` (✗ missing)
- `read:discussion` (✗ missing - optional)

### Impact
Cannot scan PRs, releases, or perform proper tier classification. Only issues (0 open) were successfully scanned.

### Fix
Update GitHub token permissions at https://github.com/settings/tokens to include `read:org`.

### Watched Repos
- aeonfun/aeon

---

See [github-monitor docs](skills/github-monitor/SKILL.md)