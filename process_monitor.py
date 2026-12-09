import json
from datetime import datetime, timedelta
from collections import defaultdict

# Load data
with open('gh-prs.json', 'r') as f:
    prs = json.load(f)

with open('gh-issues.json', 'r') as f:
    issues = json.load(f)

with open('gh-releases.json', 'r') as f:
    releases = json.load(f)

# Load recent logs for dedup
def load_recent_logs(days=2):
    seen = set()
    today = datetime(2026, 12, 9)
    for day_offset in range(days):
        date_str = (today - timedelta(days=day_offset)).strftime('%Y-%m-%d')
        log_file = f'memory/logs/{date_str}.md'
        try:
            with open(log_file, 'r') as f:
                content = f.read()
                # Look for PR/issue/release URLs in the format repo!# or repo@tag
                import re
                prs_seen = re.findall(r'(aeonfun/aeon)#!(\d+)', content)
                releases_seen = re.findall(r'(aeonfun/aeon)@([v0-9.]+)', content)
                for repo, num in prs_seen:
                    seen.add(f'{repo}!{num}')
                for repo, tag in releases_seen:
                    seen.add(f'{repo}@{tag}')
        except FileNotFoundError:
            pass
    return seen

seen = load_recent_logs(2)

# Define tiers
ACT_NOW = []
REVIEW = []
INFO = []

# 24h ago
yesterday = datetime(2026, 12, 9) - timedelta(hours=24)

# 48h ago for stale check
two_days_ago = datetime(2026, 12, 9) - timedelta(hours=48)

# 72h ago for reviewer ghosted
three_days_ago = datetime(2026, 12, 9) - timedelta(hours=72)

# 7 days ago for stale
seven_days_ago = datetime(2026, 12, 9) - timedelta(days=7)

# Process PRs
for pr in prs:
    number = pr['number']
    identifier = f'aeonfun/aeon#{number}'

    # Skip if already seen
    if identifier in seen:
        continue

    # ACT NOW rules
    is_draft = pr.get('draft', False)
    if is_draft:
        continue

    updated_at = datetime.fromisoformat(pr['updated_at'].replace('Z', '+00:00'))

    # ACT NOW: CI failing
    status_checks = pr.get('statusCheckRollup', [])
    if any(sc.get('conclusion') == 'FAILURE' for sc in status_checks):
        ACT_NOW.append({
            'type': 'PR',
            'number': number,
            'title': pr['title'],
            'url': pr['html_url'],
            'reason': f'CI failing {len([sc for sc in status_checks if sc.get("conclusion") == "FAILURE"])} checks',
            'updated_at': updated_at
        })
        continue

    # ACT NOW: reviewer ghosted (>72h with review requests)
    review_requests = pr.get('reviewRequests', [])
    if review_requests and updated_at < three_days_ago:
        ACT_NOW.append({
            'type': 'PR',
            'number': number,
            'title': pr['title'],
            'url': pr['html_url'],
            'reason': f'review requested, {int((three_days_ago - updated_at).total_seconds() / 3600)}h idle',
            'updated_at': updated_at
        })
        continue

    # REVIEW: review required, 48-72h old
    review_decision = pr.get('reviewDecision')
    if review_decision == 'REVIEW_REQUIRED' and updated_at >= two_days_ago and updated_at <= three_days_ago:
        REVIEW.append({
            'type': 'PR',
            'number': number,
            'title': pr['title'],
            'url': pr['html_url'],
            'reason': 'review requested',
            'updated_at': updated_at
        })
        continue

    # REVIEW: merge conflict markers in status checks
    status_checks = pr.get('statusCheckRollup', [])
    has_conflict = any('merge' in str(sc).lower() for sc in status_checks)
    if has_conflict:
        REVIEW.append({
            'type': 'PR',
            'number': number,
            'title': pr['title'],
            'url': pr['html_url'],
            'reason': 'merge conflict markers flagged',
            'updated_at': updated_at
        })
        continue

    # INFO: other open non-draft PRs older than 48h
    if updated_at < two_days_ago:
        INFO.append({
            'type': 'PR',
            'number': number,
            'title': pr['title'],
            'url': pr['html_url'],
            'reason': 'idle',
            'updated_at': updated_at
        })

# Process Issues
priority_labels = ['security', 'critical', 'p0', 'regression', 'outage', 'incident']
for issue in issues:
    number = issue['number']
    identifier = f'aeonfun/aeon!{number}'

    # Skip if already seen
    if identifier in seen:
        continue

    created_at = datetime.fromisoformat(issue['createdAt'].replace('Z', '+00:00'))

    # ACT NOW: priority labels
    labels = [l.get('name', '').lower() for l in issue.get('labels', [])]
    if any(label in priority_labels for label in labels):
        ACT_NOW.append({
            'type': 'issue',
            'number': number,
            'title': issue['title'],
            'url': issue['html_url'],
            'reason': f'priority label: {", ".join([l for l in labels if l in priority_labels])}',
            'created_at': created_at
        })
        continue

    # INFO: issues older than 24h without priority labels
    if created_at < yesterday:
        INFO.append({
            'type': 'issue',
            'number': number,
            'title': issue['title'],
            'url': issue['html_url'],
            'reason': 'background issue',
            'created_at': created_at
        })

# Process Releases
# Look at prior releases to determine major/minor/patch
prior_releases = []
for rel in releases:
    if rel['draft']:
        continue
    if rel['prerelease']:
        continue
    try:
        # Parse tag name (v0.1.0)
        tag_name = rel['tagName'].lstrip('v')
        parts = tag_name.split('.')
        if len(parts) >= 3:
            prior_releases.append(rel)
    except:
        pass

# Sort releases by published_at
prior_releases.sort(key=lambda r: r['published_at'])

for release in releases:
    if release['draft']:
        continue
    if release['prerelease']:
        continue

    tag_name = release['tagName']
    identifier = f'aeonfun/aeon@{tag_name}'

    # Skip if already seen
    if identifier in seen:
        continue

    published_at = datetime.fromisoformat(release['published_at'].replace('Z', '+00:00'))

    # Check if within 24h (or more recent than prior seen release)
    if published_at < yesterday and prior_releases:
        # Find if this is newer than the most recent prior release
        newest_prior = prior_releases[-1]['published_at']
        if published_at >= datetime.fromisoformat(newest_prior.replace('Z', '+00:00')):
            continue

    # Determine semver delta
    if prior_releases:
        # Compare with the most recent release before this one
        prior = prior_releases[-1]
        prior_parts = prior['tagName'].lstrip('v').split('.')
        current_parts = tag_name.lstrip('v').split('.')

        try:
            current_major = int(current_parts[0])
            current_minor = int(current_parts[1]) if len(current_parts) > 1 else 0
            current_patch = int(current_parts[2]) if len(current_parts) > 2 else 0

            prior_major = int(prior_parts[0])
            prior_minor = int(prior_parts[1]) if len(prior_parts) > 1 else 0
            prior_patch = int(prior_parts[2]) if len(prior_parts) > 2 else 0

            if current_major > prior_major:
                # Major bump
                tier = 'UPGRADE_SOON'
            elif current_minor > prior_minor:
                # Minor bump
                tier = 'FYI'
            else:
                # Patch bump or unknown
                tier = 'FYI'
        except:
            tier = 'FYI'
    else:
        tier = 'FYI'

    # Check body for keywords
    body = (release.get('body', '') + ' ' + release.get('name', '')).lower()
    if 'security' in body or 'cve' in body or 'vulnerability' in body or 'auth bypass' in body or 'patch release' in body:
        tier = 'UPGRADE_ASAP'
    elif 'breaking change' in body or 'deprecat' in body or 'removed' in body:
        tier = 'UPGRADE_SOON'

    # ACT NOW: security keywords or major bump
    if tier == 'UPGRADE_ASAP':
        ACT_NOW.append({
            'type': 'release',
            'tag': tag_name,
            'name': release['name'],
            'url': release['html_url'],
            'reason': 'security fix',
            'published_at': published_at
        })
        continue

    # FYI: minor or patch bump
    if tier == 'FYI':
        INFO.append({
            'type': 'release',
            'tag': tag_name,
            'name': release['name'],
            'url': release['html_url'],
            'reason': f'{tag_name} ({prior_parts[0]}.{prior_parts[1]}.{prior_parts[2]} -> {current_parts[0]}.{current_parts[1]}.{current_parts[2]})',
            'published_at': published_at
        })
        continue

    # Add as INFO for other cases
    INFO.append({
        'type': 'release',
        'tag': tag_name,
        'name': release['name'],
        'url': release['html_url'],
        'reason': tier,
        'published_at': published_at
    })

# Cap tiers at 5
def cap_tier(items):
    if len(items) <= 5:
        return items
    return items[:5]

ACT_NOW = cap_tier(ACT_NOW)
REVIEW = cap_tier(REVIEW)
INFO = cap_tier(INFO)

# Output
print(f"TIER_COUNTS ACT_NOW={len(ACT_NOW)} REVIEW={len(REVIEW)} INFO={len(INFO)}")
print(f"ACT_NOW:")
for item in ACT_NOW:
    print(f"  - {item['type']} {item.get('number', item.get('tag', ''))} — {item['reason']} — {item.get('url', '')}")

print(f"\nREVIEW:")
for item in REVIEW:
    print(f"  - {item['type']} {item.get('number', '')} — {item['reason']} — {item.get('url', '')}")

print(f"\nINFO:")
for item in INFO:
    print(f"  - {item['type']} {item.get('number', item.get('tag', ''))} — {item['reason']} — {item.get('url', '')}")
