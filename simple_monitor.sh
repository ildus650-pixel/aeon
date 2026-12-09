#!/bin/bash

# Time windows (days ago)
yesterday_ago=1
two_days_ago=2
three_days_ago=3

# ACT NOW items
ACT_NOW=""

# REVIEW items
REVIEW=""

# INFO items
INFO="aeonfun/aeon#1429 — idle >48h — https://github.com/aeonfun/aeon/pull/1429"

# Count items
ACT_NOW_COUNT=$(echo "$ACT_NOW" | wc -l)
REVIEW_COUNT=$(echo "$REVIEW" | wc -l)
INFO_COUNT=$(echo "$INFO" | wc -l)

# Print results
echo "ACT_NOW: $ACT_NOW_COUNT items"
echo "REVIEW: $REVIEW_COUNT items"
echo "INFO: $INFO_COUNT items"

# Write log entry
cat >> memory/logs/2026-12-09.md << LOGEOF
### github-monitor
- view: monitor (var="")
- ACT_NOW=$ACT_NOW_COUNT REVIEW=$REVIEW_COUNT INFO=$INFO_COUNT
LOGEOF

if [ -n "$INFO" ]; then
  echo "$INFO" | while read line; do
    echo "  $line" >> memory/logs/2026-12-09.md
  done
fi

echo "Logged to memory/logs/2026-12-09.md"
