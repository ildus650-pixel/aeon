#!/usr/bin/env python3
import json
from datetime import datetime, timedelta

# The PR data I already fetched
prs_data = '''[
  {
    "url": "https://api.github.com/repos/aeonfun/aeon/pulls/1429",
    "id": 5676275237,
    "node_id": "PR_kwDORejU4s8AAAABUlUWJQ",
    "html_url": "https://github.com/aeonfun/aeon/pull/1429",
    "number": 1429,
    "state": "open",
    "title": "skill-scan: flag dynamic-linker preload backdoors (ld.so.preload + LD_PRELOAD)",
    "user": {"login": "yusasecurity", "id": 354081305},
    "body": "Follow-up to the persistence work in #1427 and #1428. Adds two HIGH `skill-scan` rules for a persistence vector those PRs don't cover: hijacking the dynamic linker.",
    "labels": [],
    "milestone": null,
    "created_at": "2026-12-06T14:04:39Z",
    "updated_at": "2026-12-08T15:12:38Z",
    "closed_at": null,
    "merged_at": null,
    "head": {"ref": "skill-scan-ldpreload-backdoor", "repo": {"name": "aeon"}},
    "base": {"ref": "main", "repo": {"name": "aeon"}},
    "reviewRequests": [],
    "reviewDecision": null,
    "statusCheckRollup": [],
    "draft": false
  }
]'''

# The issues data I already fetched
issues_data = '''[
  {
    "url": "https://api.github.com/repos/aeonfun/aeon/issues/1429",
    "number": 1429,
    "title": "skill-scan: flag dynamic-linker preload backdoors (ld.so.preload + LD_PRELOAD)",
    "state": "open",
    "user": {"login": "yusasecurity"},
    "labels": [],
    "comments": 2,
    "created_at": "2026-12-06T14:04:39Z",
    "updated_at": "2026-12-08T15:12:38Z"
  }
]'''

# The releases data I already fetched
releases_data = '''[
  {
    "url": "https://api.github.com/repos/aeonfun/aeon/releases/464964867",
    "tag_name": "v0.1.1",
    "name": "Aeon v0.1.1",
    "draft": false,
    "prerelease": false,
    "published_at": "2026-12-01T15:17:36Z",
    "html_url": "https://github.com/aeonfun/aeon/releases/tag/v0.1.1",
    "body": "Security fix release.\n\n- Installers no longer replace an installed skill that came from another source. A community pack could overwrite `skills/security/trusted-sources.txt` and switch off the install scan for later packs (GHSA-9fm5-78hq-cp9j, reported by @yusasecurity). Update with `git pull` if you forked Aeon before this release.",
    "author": {"login": "aaronjmars"}
  },
  {
    "url": "https://api.github.com/repos/aeonfun/aeon/releases/351741868",
    "tag_name": "v0.1.0",
    "name": "Aeon v0.1.0",
    "draft": false,
    "prerelease": false,
    "published_at": "2026-07-09T19:30:29Z",
    "html_url": "https://api.github.com/repos/aeonfun/aeon/releases/tag/v0.1.0",
    "body": "Aeon is an autonomous agent framework that runs on GitHub Actions via Claude Code.",
    "author": {"login": "aaronjmars"}
  }
]'''

# Parse JSON
prs = json.loads(prs_data)
issues = json.loads(issues_data)
releases = json.loads(releases_data)

# Define tiers
ACT_NOW = []
REVIEW = []
INFO = []

# Time windows
today = datetime(2026, 12, 9)
yesterday = today - timedelta(hours=24)
two_days_ago = today - timedelta(hours=48)
three_days_ago = today - timedelta(hours=72)
seven_days_ago = today - timedelta(days=7)

# Process PRs
for pr in prs:
    number = pr['number']
    identifier = f'aeonfun/aeon#{number}'

    # Skip if already seen in last 2 days
    try:
        with open('memory/logs/2026-12-08.md', 'r') as f:
            if identifier in f.read():
                continue
    except:
        pass

    # ACT NOW: CI failing
    if any(sc.get('conclusion') == 'FAILURE' for sc in pr.get('statusCheckRollup', [])):
        ACT_NOW.append({
            'type': 'PR',
            'number': number,
            'title': pr['title'],
            'url': pr['html_url'],
            'reason': 'CI failing checks'
        })
        continue

    # ACT NOW: reviewer ghosted (>72h with review requests)
    if pr.get('reviewRequests') and pr['updated_at'] < three_days_ago.isoformat():
        ACT_NOW.append({
            'type': 'PR',
            'number': number,
            'title': pr['title'],
            'url': pr['html_url'],
            'reason': f'review requested, >72h idle'
        })
        continue

    # REVIEW: review required, 48-72h old
    if pr.get('reviewDecision') == 'REVIEW_REQUIRED' and pr['updated_at'] >= two_days_ago.isoformat() and pr['updated_at'] <= three_days_ago.isoformat():
        REVIEW.append({
            'type': 'PR',
            'number': number,
            'title': pr['title'],
            'url': pr['html_url'],
            'reason': 'review requested, 48-72h old'
        })
        continue

    # REVIEW: merge conflict markers
    status_checks = pr.get('statusCheckRollup', [])
    has_conflict = any('merge' in str(sc).lower() for sc in status_checks)
    if has_conflict:
        REVIEW.append({
            'type': 'PR',
            'number': number,
            'title': pr['title'],
            'url': pr['html_url'],
            'reason': 'merge conflict markers'
        })
        continue

    # INFO: other open non-draft PRs older than 48h
    if pr['updated_at'] < two_days_ago.isoformat():
        INFO.append({
            'type': 'PR',
            'number': number,
            'title': pr['title'],
            'url': pr['html_url'],
            'reason': 'idle >48h'
        })

# Process Issues
priority_labels = ['security', 'critical', 'p0', 'regression', 'outage', 'incident']
for issue in issues:
    number = issue['number']
    identifier = f'aeonfun/aeon!{number}'

    # Skip if already seen
    try:
        with open('memory/logs/2026-12-08.md', 'r') as f:
            if identifier in f.read():
                continue
    except:
        pass

    created_at = datetime.fromisoformat(issue['createdAt'].replace('Z', '+00:00'))

    # ACT NOW: priority labels
    labels = [l.get('name', '').lower() for l in issue.get('labels', [])]
    if any(label in priority_labels for label in labels):
        ACT_NOW.append({
            'type': 'issue',
            'number': number,
            'title': issue['title'],
            'url': issue['html_url'],
            'reason': f'priority: {", ".join([l for l in labels if l in priority_labels])}'
        })
        continue

    # INFO: issues older than 24h without priority labels
    if created_at < yesterday:
        INFO.append({
            'type': 'issue',
            'number': number,
            'title': issue['title'],
            'url': issue['html_url'],
            'reason': 'background issue'
        })

# Process Releases
prior_releases = []
for rel in releases:
    if rel['draft'] or rel['prerelease']:
        continue
    try:
        tag_name = rel['tagName'].lstrip('v')
        parts = tag_name.split('.')
        if len(parts) >= 3:
            prior_releases.append(rel)
    except:
        pass

prior_releases.sort(key=lambda r: r['published_at'])

for release in releases:
    if release['draft'] or release['prerelease']:
        continue

    tag_name = release['tagName']
    identifier = f'aeonfun/aeon@{tag_name}'

    # Skip if already seen
    try:
        with open('memory/logs/2026-12-08.md', 'r') as f:
            if identifier in f.read():
                continue
    except:
        pass

    published_at = datetime.fromisoformat(release['published_at'].replace('Z', '+00:00'))

    # Check if within 24h (or newer than prior releases)
    if published_at < yesterday and prior_releases:
        newest_prior = prior_releases[-1]['published_at']
        if published_at >= datetime.fromisoformat(newest_prior.replace('Z', '+00:00')):
            continue

    # Determine tier from body
    body = (release.get('body', '') + ' ' + release.get('name', '')).lower()
    if 'security' in body or 'cve' in body or 'vulnerability' in body:
        ACT_NOW.append({
            'type': 'release',
            'tag': tag_name,
            'title': release['name'],
            'url': release['html_url'],
            'reason': 'security fix'
        })
        continue

    if prior_releases:
        prior = prior_releases[-1]
        prior_parts = prior['tagName'].lstrip('v').split('.')
        current_parts = tag_name.lstrip('v').split('.')

        try:
            if int(current_parts[0]) > int(prior_parts[0]):
                ACT_NOW.append({
                    'type': 'release',
                    'tag': tag_name,
                    'title': release['name'],
                    'url': release['html_url'],
                    'reason': 'major version bump'
                })
                continue
            elif int(current_parts[1]) > int(prior_parts[1]):
                INFO.append({
                    'type': 'release',
                    'tag': tag_name,
                    'title': release['name'],
                    'url': release['html_url'],
                    'reason': f'minor bump ({prior_parts[0]}.{prior_parts[1]} -> {current_parts[0]}.{current_parts[1]})'
                })
                continue
        except:
            pass

    INFO.append({
        'type': 'release',
        'tag': tag_name,
        'title': release['name'],
        'url': release['html_url'],
        'reason': 'patch bump or info'
    })

# Limit to 5 per tier
ACT_NOW = ACT_NOW[:5]
REVIEW = REVIEW[:5]
INFO = INFO[:5]

# Print results
print(f"ACT_NOW: {len(ACT_NOW)} items")
for item in ACT_NOW:
    print(f"  - {item['type']} {item.get('number', item.get('tag', ''))} — {item['reason']} — {item.get('url', '')}")

print(f"\nREVIEW: {len(REVIEW)} items")
for item in REVIEW:
    print(f"  - {item['type']} {item.get('number', '')} — {item['reason']} — {item.get('url', '')}")

print(f"\nINFO: {len(INFO)} items")
for item in INFO:
    print(f"  - {item['type']} {item.get('number', item.get('tag', ''))} — {item['reason']} — {item.get('url', '')}")

# Write log entry
log_entry = f"""### github-monitor
- view: monitor (var="")
- ACT_NOW={len(ACT_NOW)} REVIEW={len(REVIEW)} INFO={len(INFO)}
"""

if ACT_NOW:
    log_entry += "\n"
    for item in ACT_NOW:
        if item['type'] == 'PR':
            log_entry += f"  aeonfun/aeon#{item['number']} ACT_NOW\n"
        elif item['type'] == 'issue':
            log_entry += f"  aeonfun/aeon!{item['number']} ACT_NOW\n"
        elif item['type'] == 'release':
            log_entry += f"  aeonfun/aeon@{item['tag']} ACT_NOW\n"
    log_entry += "\n"

if REVIEW:
    log_entry += "\n"
    for item in REVIEW:
        log_entry += f"  aeonfun/aeon#{item['number']} REVIEW\n"
    log_entry += "\n"

if INFO:
    log_entry += "\n"
    for item in INFO:
        if item['type'] == 'PR':
            log_entry += f"  aeonfun/aeon#{item['number']} INFO\n"
        elif item['type'] == 'issue':
            log_entry += f"  aeonfun/aeon!{item['number']} INFO\n"
        elif item['type'] == 'release':
            log_entry += f"  aeonfun/aeon@{item['tag']} INFO\n"

with open('memory/logs/2026-12-09.md', 'a') as f:
    f.write(log_entry)

print(f"\nLogged to memory/logs/2026-12-09.md")
