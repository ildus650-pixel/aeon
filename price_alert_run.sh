#!/bin/bash
set -e

# Step 1: Parse var — empty => MODE=execute, no targets
TODAY="2026-12-12"
MODE="execute"
TARGETS=()"

mkdir -p memory/topics
STATE_FILE="memory/topics/price-alert-state.json"
[ -f "$STATE_FILE" ] || printf '{"contract":null,"chain":null,"ath":null,"last_alerts":{"ath":null,"sharp_move":null,"target_hit":null},"targets":{}}' > "$STATE_FILE"

# Step 2: Resolve tracked token from MEMORY.md
TOKEN_ROW=$(grep -A2 '^| Token |' memory/MEMORY.md | tail -1)
CONTRACT=$(printf '%s' "$TOKEN_ROW" | sed 's/|/ /g' | awk '{print $2}')
CHAIN=$(printf '%s' "$TOKEN_ROW" | sed 's/|/ /g' | awk '{print $3}' | tr '[:upper:]' '[:lower:]')
echo "Contract: $CONTRACT | Chain: $CHAIN"

if ! printf '%s' "$CONTRACT" | grep -Eq '^0x[0-9a-fA-F]{40}$'; then
  echo "PRICE_ALERT_NO_TOKEN"; exit 0
fi

STATE_CONTRACT=$(jq -r '.contract // "null"' "$STATE_FILE")
if [ "$STATE_CONTRACT" != "null" ] && [ "$STATE_CONTRACT" != "$CONTRACT" ]; then
  echo "PRICE_ALERT_TOKEN_CHANGED"
  printf '{"contract":"%s","chain":"%s","ath":null,"last_alerts":{"ath":null,"sharp_move":null,"target_hit":null},"targets":{}}' "$CONTRACT" "$CHAIN" > "$STATE_FILE"
fi

# Step 3: Fetch current price (deepest pool on chain)
sleep 2
RESP=$(curl -fsS "https://api.dexscreener.com/latest/dex/tokens/${CONTRACT}" 2>/dev/null || printf '')
if [ -z "$RESP" ]; then echo "PRICE_ALERT_FETCH_FAIL"; exit 1; fi
printf '%s' "$RESP" | jq empty 2>/dev/null || { echo "PRICE_ALERT_FETCH_FAIL"; exit 1; }

DEEPEST=$(printf '%s' "$RESP" | jq -c --arg chain "$CHAIN" '
  [.pairs[] | select(.chainId == $chain)] |
  if length > 0 then max_by(.liquidity.usd) else [.pairs[]] | max_by(.liquidity.usd) end')
CURRENT_PRICE=$(printf '%s' "$DEEPEST" | jq -r '.priceUsd')
H1=$(printf '%s' "$DEEPEST" | jq -r '(.priceChange.h1 // 0)')
H24=$(printf '%s' "$DEEPEST" | jq -r '(.priceChange.h24 // 0)')
POOL_URL=$(printf '%s' "$DEEPEST" | jq -r '.url')
POOL_LIQ=$(printf '%s' "$DEEPEST" | jq -r '.liquidity.usd')

echo "Deepest pool: \$${POOL_LIQ} liquidity | price=\$${CURRENT_PRICE} | h1=${H1}% | h24=${H24}% | url=${POOL_URL}"

PRICE_OK=$(python3 -c "import sys; f=float(sys.argv[1]); print('ok' if f>0 else 'bad')" "$CURRENT_PRICE" 2>/dev/null || printf 'bad')
if [ "$PRICE_OK" != "ok" ]; then echo "PRICE_ALERT_BAD_PRICE"; exit 1; fi

# Step 4: ATH gate
PRIOR_ATH=$(jq -r '.ath.price_usd // "null"' "$STATE_FILE")
NOW=$(date -u +%FT%TZ)
NEW_ATH=$(python3 -c "
import sys
cur = float(sys.argv[1])
prior = sys.argv[2]
if prior == 'null':
    print('true')
else:
    print('true' if cur > float(prior) else 'false')
" "$CURRENT_PRICE" "$PRIOR_ATH")

ATH_VERDICT="QUIET"
if [ "$NEW_ATH" = "true" ]; then
  jq --arg ts "$NOW" --arg price "$CURRENT_PRICE" \
    '.ath.price_usd = ($price|tonumber) | .ath.observed_at = $ts' \
    "$STATE_FILE" > /tmp/ath_state.json && mv /tmp/ath_state.json "$STATE_FILE"
  LAST_ATH_ALERT=$(jq -r '.last_alerts.ath // "null"' "$STATE_FILE")
  SUPPRESS=false
  if [ "$PRIOR_ATH" = "null" ]; then
    SUPPRESS=true; ATH_VERDICT="ATH_BASELINE"
  elif [ "$LAST_ATH_ALERT" != "null" ]; then
    ALERT_EPOCH=$(date -d "$LAST_ATH_ALERT" +%s 2>/dev/null || printf 0)
    NOW_EPOCH=$(date -u +%s)
    if [ "$NOW_EPOCH" -lt $((ALERT_EPOCH + 14400)) ]; then SUPPRESS=true; ATH_VERDICT="ATH_DEDUPED"; fi
  fi
  if [ "$SUPPRESS" = "false" ]; then
    ATH_VERDICT="ATH"
    jq --arg ts "$NOW" '.last_alerts.ath = $ts' "$STATE_FILE" > /tmp/la.json && mv /tmp/la.json "$STATE_FILE"
    jq --arg ts "$NOW" '.ath.announced_at = $ts' "$STATE_FILE" > /tmp/la.json && mv /tmp/la.json "$STATE_FILE"
  fi
fi
echo "ATH gate: ${ATH_VERDICT} (prior=${PRIOR_ATH}, current=${CURRENT_PRICE})"

# Step 5: Sharp-move gate
SHARP_VERDICT="QUIET"
IS_SHARP=$(python3 -c "import sys; print('yes' if abs(float(sys.argv[1])) >= 20.0 else 'no')" "$H1")
if [ "$IS_SHARP" = "yes" ]; then
  LAST_SHARP=$(jq -r '.last_alerts.sharp_move // "null"' "$STATE_FILE")
  SUPPRESS=false
  if [ "$LAST_SHARP" != "null" ]; then
    ALERT_EPOCH=$(date -d "$LAST_SHARP" +%s 2>/dev/null || printf 0)
    NOW_EPOCH=$(date -u +%s)
    if [ "$NOW_EPOCH" -lt $((ALERT_EPOCH + 14400)) ]; then SUPPRESS=true; fi
  fi
  if [ "$SUPPRESS" = "true" ]; then
    SHARP_VERDICT="SHARP_MOVE_DEDUPED"
  else
    SHARP_VERDICT="SHARP_MOVE"
    jq --arg ts "$NOW" '.last_alerts.sharp_move = $ts' "$STATE_FILE" > /tmp/la.json && mv /tmp/la.json "$STATE_FILE"
  fi
fi
echo "Sharp-move gate: ${SHARP_VERDICT} (h1=${H1}%)"

# Step 6: Targets — none this run
echo "Targets evaluated: none"

# Step 7: Combine verdicts
VERDICT="PRICE_ALERT_OK"
if [ "$ATH_VERDICT" = "ATH" ]; then VERDICT="PRICE_ALERT_ATH"
elif [ "$SHARP_VERDICT" = "SHARP_MOVE" ]; then VERDICT="PRICE_ALERT_SHARP_MOVE"; fi
echo "Run verdict: ${VERDICT}"

# Step 8: Persist state
jq --arg ts "$NOW" --arg c "$CONTRACT" --arg ch "$CHAIN" \
  '.last_run_at = $ts | .contract = $c | .chain = $ch' \
  "$STATE_FILE" > /tmp/state_new.json && mv /tmp/state_new.json "$STATE_FILE"
jq empty "$STATE_FILE" && echo "State validated OK"

# Step 9: Log
PRICE_FMT=$(python3 -c "print(f'{float($CURRENT_PRICE):.4e}')" 2>/dev/null || printf '%s' "$CURRENT_PRICE")
ATH_FMT=$(jq -r '.ath.price_usd // 0' "$STATE_FILE" | xargs python3 -c "import sys; print(f'{float(sys.argv[1]):.4e}')" 2>/dev/null || printf '0')
ATH_OBS_DATE=$(jq -r '.ath.observed_at // "unknown"' "$STATE_FILE" | cut -dT -f1)
ATH_OBS_TIME=$(jq -r '.ath.observed_at // "unknown"' "$STATE_FILE" | cut -dT -f2 | cut -dZ -f1)
ATH_STATUS="UNCHANGED"
[ "$NEW_ATH" = "true" ] && ATH_STATUS="NEW"
{
  printf '\n'
  printf '## Price Threshold Alert\n'
  printf -- '- **Skill**: price-alert\n'
  printf -- '- **Token**: WBTC (%s)\n' "$CONTRACT"
  printf -- '- **Current**: $%s | 1h: ±%s%% | 24h: ±%s%%\n' "$CURRENT_PRICE" "$H1" "$H24"
  printf -- '- **ATH**: $%s (set %s %s UTC) [%s]\n' "$ATH_FMT" "$ATH_OBS_DATE" "$ATH_OBS_TIME" "$ATH_STATUS"
  printf -- '- **Sharp-move gate**: %s\n' "$SHARP_VERDICT"
  printf -- '- **Targets evaluated**: none\n'
  printf -- '- **Verdicts fired**: NONE\n'
  printf -- '- **Notifications sent**: 0\n'
  printf -- '- **Status**: %s\n' "$VERDICT"
} >> "memory/logs/${TODAY}.md"

echo "DONE verdict=${VERDICT}"
