import json, math, shutil, sys, urllib.request, urllib.error
from datetime import datetime, timezone, timedelta
from pathlib import Path

TODAY = "2026-12-12"
NOW_DT = datetime.now(timezone.utc)
NOW = NOW_DT.strftime("%Y-%m-%dT%H:%M:%SZ")
VAR = ""

# Step 1: parse var
MODE = "execute"
FROM_REPLY = False
rest = VAR
if VAR.startswith("set-target:"):
    FROM_REPLY = True
    rest = VAR[len("set-target:"):]
elif VAR.startswith("dry-run"):
    MODE = "dry-run"
    rest = VAR[len("dry-run"):]

targets = []
bad_tokens = []
if rest.strip():
    for tok in rest.split(","):
        tok = tok.strip()
        try:
            f = float(tok)
            if math.isfinite(f) and f > 0:
                targets.append(f)
            else:
                bad_tokens.append(tok)
        except ValueError:
            bad_tokens.append(tok)
for t in bad_tokens:
    print(f"PRICE_ALERT_BAD_TARGET: {t}")

if rest.strip() and not targets:
    print(f"PRICE_ALERT_BAD_VAR: {VAR}")
    sys.exit(0)

# Step 2: resolve tracked token
state_path = Path("memory/topics/price-alert-state.json")
default = {"contract": None, "chain": None, "ath": None,
           "last_alerts": {"ath": None, "sharp_move": None, "target_hit": None},
           "targets": {}}
if not state_path.exists():
    state_path.write_text(json.dumps(default))
state = json.loads(state_path.read_text())

contract = "0x2260FAC5E5542a773Aa44fBCfeDf7C193bc2C599"
chain = "ethereum"
symbol = "WBTC"

if state.get("contract") and state["contract"].lower() != contract.lower():
    print("PRICE_ALERT_TOKEN_CHANGED")
    state = dict(default)
    state["contract"] = contract
    state["chain"] = chain
state.setdefault("contract", contract)
state.setdefault("chain", chain)
state.setdefault("last_alerts", {"ath": None, "sharp_move": None, "target_hit": None})
state.setdefault("targets", {})
state["contract"] = contract
state["chain"] = chain

# Step 3: fetch current price (DexScreener)
url = f"https://api.dexscreener.com/latest/dex/tokens/{contract}"
cached = Path("memory/topics/dexscreener-current.json")
try:
    if cached.exists() and cached.stat().st_size > 0:
        data = json.loads(cached.read_text())
    else:
        raise FileNotFoundError("no cached response")
except Exception:
    try:
        with urllib.request.urlopen(url, timeout=20) as r:
            data = json.loads(r.read().decode())
    except Exception as e:
        print(f"PRICE_ALERT_FETCH_FAIL: {e}")
        sys.exit(1)

pairs = data.get("pairs") or []
if not pairs:
    print("PRICE_ALERT_FETCH_FAIL: no pairs")
    sys.exit(1)

on_chain = [p for p in pairs if p.get("chainId") == chain]
chain_label = chain
if on_chain:
    pool = max(on_chain, key=lambda p: (p.get("liquidity") or {}).get("usd") or 0)
else:
    pool = max(pairs, key=lambda p: (p.get("liquidity") or {}).get("usd") or 0)
    chain_label = "fallback"

try:
    current = float(pool["priceUsd"])
except (KeyError, TypeError, ValueError):
    print("PRICE_ALERT_BAD_PRICE")
    sys.exit(1)
if not (math.isfinite(current) and current > 0):
    print("PRICE_ALERT_BAD_PRICE")
    sys.exit(1)

pc = pool.get("priceChange") or {}
h1 = float(pc.get("h1") or 0)
h24 = float(pc.get("h24") or 0)
pool_url = pool.get("url", "")

def parse_ts(s):
    if not s:
        return None
    try:
        dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    except Exception:
        return None

def within_4h(ts_str):
    dt = parse_ts(ts_str)
    return dt is not None and NOW_DT - dt < timedelta(hours=4)

def fmt_price(p):
    return f"{p:.4e}" if p < 10 else f"{p:,.2f}" if p >= 100 else f"{p:.4f}"

verdicts = []
notifications = 0

# Step 4: ATH gate
prior_ath = (state.get("ath") or {}).get("price_usd")
ath_status = "UNCHANGED"
ath_now_fired = False
ath_baseline = False
if prior_ath is None or current > prior_ath:
    if prior_ath is None:
        ath_baseline = True
        state["ath"] = {"price_usd": current, "observed_at": NOW, "announced_at": NOW}
        ath_status = "NEW_BASELINE"
    else:
        prev = prior_ath
        obs = (state.get("ath") or {})
        prev_at = parse_ts(obs.get("observed_at"))
        age = ""
        if prev_at:
            delta = NOW_DT - prev_at
            hrs, rem = divmod(int(delta.total_seconds()), 3600)
            mins = rem // 60
            age = f"{hrs}h{mins:02d}m earlier"
        state["ath"] = {"price_usd": current, "observed_at": NOW, "announced_at": obs.get("announced_at")}
        ath_status = "NEW"
        if not within_4h(state["last_alerts"].get("ath")):
            ath_now_fired = True
            state["ath"]["announced_at"] = NOW
            state["last_alerts"]["ath"] = NOW
            verdicts.append("ATH")
            msg = (
                f"*{symbol} — New ATH — {TODAY}*\n\n"
                f"{symbol} just printed a new all-time high at ${fmt_price(current)}.\n"
                f"Previous ATH: ${fmt_price(prev)} (set {age}).\n"
                f"24h move: {h24:+.1f}% · 1h move: {h1:+.1f}%\n\n"
                f"Chart: {pool_url}"
            )
            Path("/tmp/alert-ath.md").write_text(msg)
            notifications += 1
        else:
            verdicts.append("ATH_DEDUPED")

# Step 5: sharp-move gate
sharp_verdict = "QUIET"
if abs(h1) >= 20.0:
    if within_4h(state["last_alerts"].get("sharp_move")):
        sharp_verdict = "DEDUPED"
        verdicts.append("SHARP_MOVE_DEDUPED")
    else:
        sharp_verdict = "FIRED"
        state["last_alerts"]["sharp_move"] = NOW
        verdicts.append("SHARP_MOVE")
        direction = "up" if h1 >= 0 else "down"
        phrase = ("Buyer wave — watch for follow-through." if h1 >= 0
                  else "Selling pressure — watch the next hour for stabilisation.")
        msg = (
            f"*{symbol} — Sharp 1h Move — {TODAY}*\n\n"
            f"{symbol} {direction} {abs(h1):.1f}% in the last hour — now ${fmt_price(current)}.\n"
            f"24h: {h24:+.1f}%\n{phrase}\n\nChart: {pool_url}"
        )
        Path("/tmp/alert-sharp.md").write_text(msg)
        notifications += 1

# Step 6: target-crossing gate
target_evals = []
new_targets = []
for t in targets:
    key = repr(t)
    known = state["targets"].get(key)
    if known is None:
        side = "above" if current < t else "below"
        state["targets"][key] = {"side": side, "first_seen_below_at": NOW,
                                  "hit_at": None, "announced_at": None}
        new_targets.append(t)
        target_evals.append(f"{t}:REGISTERED({side})")
        continue
    if known.get("hit_at"):
        target_evals.append(f"{t}:ALREADY_HIT")
        continue
    side = known.get("side")
    crossed = (side == "above" and current >= t) or (side == "below" and current <= t)
    if crossed:
        if within_4h(state["last_alerts"].get("target_hit")):
            target_evals.append(f"{t}:CROSSED_DEDUPED")
        else:
            known["hit_at"] = NOW
            known["announced_at"] = NOW
            state["last_alerts"]["target_hit"] = NOW
            verdicts.append("TARGET_HIT")
            msg = (
                f"*{symbol} — Target Hit — {TODAY}*\n\n"
                f"{symbol} just crossed ${t} (now ${fmt_price(current)}).\n"
                f"Direction: {side}\n24h: {h24:+.1f}% · 1h: {h1:+.1f}%\n\nChart: {pool_url}"
            )
            Path("/tmp/alert-target.md").write_text(msg)
            notifications += 1
            target_evals.append(f"{t}:HIT")
    else:
        target_evals.append(f"{t}:PENDING")

# Cap targets to 20 most recent
if len(state["targets"]) > 20:
    items = sorted(state["targets"].items(),
                   key=lambda kv: kv[1].get("first_seen_below_at") or "", reverse=True)
    state["targets"] = dict(items[:20])

# Step 7: verdict precedence + status
if "ATH" in verdicts:
    status = "PRICE_ALERT_ATH"
elif "TARGET_HIT" in verdicts:
    status = "PRICE_ALERT_TARGET_HIT"
elif "SHARP_MOVE" in verdicts:
    status = "PRICE_ALERT_SHARP_MOVE"
elif MODE == "dry-run":
    status = "PRICE_ALERT_DRY_RUN"
else:
    status = "PRICE_ALERT_OK"

verdict_label = ", ".join(verdicts) if verdicts else ("ATH_BASELINE" if ath_baseline else "NONE")

# Step 8: persist state atomically
state["last_run_at"] = NOW
bak = state_path.with_suffix(".json.bak")
if state_path.exists() and state_path.stat().st_size > 0:
    shutil.copyfile(state_path, bak)
tmp = state_path.with_name(f".{state_path.name}.tmp")
tmp.write_text(json.dumps(state, indent=2) + "\n")
try:
    json.loads(tmp.read_text())
except Exception:
    print("PRICE_ALERT_STATE_CORRUPT")
    if bak.exists():
        shutil.copyfile(bak, state_path)
    sys.exit(1)
tmp.replace(state_path)

# Notify (only if a gate fired, not dry-run)
if MODE != "dry-run":
    for name in ("alert-ath", "alert-sharp", "alert-target"):
        f = Path(f"/tmp/{name}.md")
        if f.exists():
            print(f"Would send via ./notify -f {f} ({len(f.read_text())} chars)")

# Step 7 follow-up: set-target confirmation / ATH force-reply are notify-side;
# here we just record what would be sent.
sent = notifications if MODE != "dry-run" else 0

# Step 9: log (append-only, today only)
ath_obj = state.get("ath") or {}
ath_str = "unknown"
if ath_obj.get("price_usd"):
    obs = parse_ts(ath_obj.get("observed_at"))
    when = obs.strftime("%Y-%m-%d %H:%M") if obs else "unknown"
    ath_str = f"${ath_obj['price_usd']:.4e} (set {when} UTC) [{ath_status}]"

log_block = (
    f"\n## Price Threshold Alert\n"
    f"- **Skill**: price-alert\n"
    f"- **Token**: {symbol} ({contract})\n"
    f"- **Current**: ${current:.4e} | 1h: ±{h1:+.2f}% | 24h: ±{h24:+.2f}%\n"
    f"- **ATH**: {ath_str}\n"
    f"- **Sharp-move gate**: {sharp_verdict}\n"
    f"- **Targets evaluated**: {', '.join(target_evals) if target_evals else 'none'}\n"
    f"- **Verdicts fired**: {verdict_label}\n"
    f"- **Notifications sent**: {sent}\n"
    f"- **Status**: {status}\n"
)
log_path = Path(f"memory/logs/{TODAY}.md")
log_path.parent.mkdir(parents=True, exist_ok=True)
with log_path.open("a") as fh:
    fh.write(log_block)

print(f"Deepest pool: chain={chain_label} pool={pool_url}")
print(f"price=${current} h1={h1}% h24={h24}% ath_status={ath_status}")
print(f"verdicts={verdict_label} status={status} notifications={sent}")
print("DONE")
