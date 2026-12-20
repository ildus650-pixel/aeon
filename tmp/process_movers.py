#!/usr/bin/env python3
"""Process CoinGecko markets + trending into token-movers report per SKILL.md."""

import glob
import json
import re

MARKETS = "/home/runner/work/aeon/aeon/tmp/markets.json"
TRENDING = "/home/runner/work/aeon/aeon/tmp/trending.json"
LOG_DIR = "/home/runner/work/aeon/aeon/memory/logs"
TODAY = "2026-12-20"
OUT_MD = "/home/runner/work/aeon/aeon/tmp/token-movers-report.md"

STABLECOIN_IDS = {
    "tether", "usd-coin", "dai", "first-digital-usd", "usde", "tusd", "usdd",
    "pyusd", "fdusd", "paxg",
}
STABLE_PREFIXES = ("usd", "eur", "gbp")


def load_json(path):
    with open(path) as f:
        return json.load(f)


coins = load_json(MARKETS)
tdata = load_json(TRENDING)
trending_items = tdata.get("coins", [])
trending_ids = {c["item"]["id"] for c in trending_items}

# ---- filter ----
filtered = []
for c in coins:
    sym = (c.get("symbol") or "").upper()
    name = (c.get("name") or "").lower()
    cid = c.get("id", "")
    if cid in STABLECOIN_IDS:
        continue
    if sym.startswith(STABLE_PREFIXES):
        continue
    if "stablecoin" in name:
        continue
    vol = c.get("total_volume") or 0
    if vol < 1_000_000:
        continue
    chg = c.get("price_change_percentage_24h_in_currency")
    if chg is None:
        continue
    filtered.append(c)

print(f"markets total={len(coins)} filtered={len(filtered)}")

# ---- market pulse (top 100 by mcap after filters; median of top 50) ----
top100 = sorted(filtered, key=lambda c: c.get("market_cap") or 0, reverse=True)[:100]
pos = sum(1 for c in top100 if (c.get("price_change_percentage_24h_in_currency") or 0) > 0)
top50_changes = sorted(
    (c.get("price_change_percentage_24h_in_currency") or 0) for c in top100[:50]
)
med50 = top50_changes[len(top50_changes) // 2] if top50_changes else 0


def pct_str(v):
    return f"{v:+.1f}%"


def money_usd(v):
    if v >= 1e9:
        s = f"${v/1e9:.2f}B"
    elif v >= 1e6:
        s = f"${v/1e6:.1f}M"
    elif v >= 1e3:
        s = f"${v/1e3:.0f}k"
    else:
        s = f"${v:.2f}"
    return s.rstrip("0").rstrip(".")


def price_str(v):
    if v is None:
        return "$?"
    if v < 0.01:
        return f"${v:.6f}"
    return f"${v:,.4g}"


# ---- winners / losers ----
winners = sorted(
    filtered, key=lambda c: c.get("price_change_percentage_24h_in_currency") or -1e9,
    reverse=True,
)[:10]
losers = sorted(
    filtered, key=lambda c: c.get("price_change_percentage_24h_in_currency") or 1e9,
)[:10]

# ---- dedup vs last 2 days logs ----
recent_text = ""
for path in sorted(glob.glob(f"{LOG_DIR}/2026-12-1{7,8,9}.md")):
    try:
        with open(path) as f:
            recent_text += f.read() + "\n"
    except FileNotFoundError:
        pass
try:
    with open(f"{LOG_DIR}/{TODAY}.md") as f:
        recent_text += f.read() + "\n"
except FileNotFoundError:
    pass


def appeared_recently(sym, direction):
    pat = re.compile(rf"{re.escape(sym)}\s*\(([+-]?[\d.]+)%\)")
    for m in pat.finditer(recent_text):
        val = float(m.group(1))
        if direction == "up" and val > 0:
            return True
        if direction == "down" and val < 0:
            return True
    return False


# ---- tags ----
def tags_for(c):
    tags = []
    chg24 = c.get("price_change_percentage_24h_in_currency") or 0
    chg7 = c.get("price_change_percentage_7d_in_currency") or 0
    mcap = c.get("market_cap") or 0
    rank = c.get("market_cap_rank") or 9999
    vol = c.get("total_volume") or 0
    cid = c.get("id", "")
    in_trend = cid in trending_ids

    if in_trend and chg24 > 0:
        tags.append("TRENDING+UP")
    if in_trend and chg24 < 0:
        tags.append("TRENDING+DOWN")
    if chg24 > 15 and chg7 > 25:
        tags.append("BREAKOUT")
    if chg24 > 20 and chg7 < 0:
        tags.append("FADE")
    if chg24 < -10 and vol / max(mcap, 1) > 0.25:
        tags.append("CAPITULATION")
    if rank > 150 and chg24 > 30:
        tags.append("PUMP-RISK")
    if mcap < 50_000_000:
        tags.append("MICROCAP")
    if rank <= 20:
        tags.append("MAJOR")
    return tags[:2]


def filter_recent(entries):
    kept = []
    for c in entries:
        sym = c.get("symbol", "").upper()
        chg = c.get("price_change_percentage_24h_in_currency") or 0
        direction = "up" if chg > 0 else "down"
        if appeared_recently(sym, direction):
            t = tags_for(c)
            new_tag = any(x in ("PUMP-RISK", "BREAKOUT", "CAPITULATION") for x in t)
            if not new_tag:
                print(f"skipping repeat {sym} ({chg:+.1f}%, no new tag)")
                continue
        kept.append(c)
    return kept


winners = filter_recent(winners)
losers = filter_recent(losers)

# ---- notable ----
notable_dedup = []
seen_ids = set()
for c in winners + losers:
    t = tags_for(c)
    if any(x in ("TRENDING+UP", "BREAKOUT", "CAPITULATION", "PUMP-RISK") for x in t):
        if c["id"] in seen_ids:
            continue
        seen_ids.add(c["id"])
        notable_dedup.append((c, t))


def fmt_entry(c):
    sym = c.get("symbol", "").upper()
    name = c.get("name", "")
    chg24 = c.get("price_change_percentage_24h_in_currency") or 0
    chg7 = c.get("price_change_percentage_7d_in_currency") or 0
    chg1 = c.get("price_change_percentage_1h_in_currency") or 0
    vol = c.get("total_volume") or 0
    mcap = c.get("market_cap") or 0
    rank = c.get("market_cap_rank") or "?"
    price = c.get("current_price")
    t = tags_for(c)
    tagstr = f"[{'] ['.join(t)}]" if t else "[]"
    return (
        f"{sym} ({name}) — {price_str(price)}  "
        f"{pct_str(chg24)} / 7d {pct_str(chg7)} / 1h {pct_str(chg1)}  "
        f"• {money_usd(vol)} / #{rank}  {tagstr}"
    )


# ---- build message ----
lines = []
lines.append(f"*Token Movers — {TODAY}*")
lines.append("")
lines.append(
    f"_Broad {'risk-on' if pos >= 60 else 'risk-off' if pos <= 40 else 'mixed'} "
    f"tape — {pos}/100 top coins green, median {med50:+.1f}% (top 50)._"
)
lines.append("")
lines.append("*Top Winners (24h)*")
for i, c in enumerate(winners, 1):
    lines.append(f"{i}. {fmt_entry(c)}")
lines.append("")
lines.append("*Top Losers (24h)*")
for i, c in enumerate(losers, 1):
    lines.append(f"{i}. {fmt_entry(c)}")
lines.append("")
lines.append("*Trending*")
for i, item in enumerate(trending_items[:7], 1):
    it = item["item"]
    sym = it["symbol"].upper()
    name = it["name"]
    rank = it.get("market_cap_rank") or "?"
    data = it.get("data", {})
    if not isinstance(data, dict):
        data = {}
    price = data.get("price")
    chg24 = data.get("price_change_percentage_24h", {}).get("usd") if isinstance(data.get("price_change_percentage_24h"), dict) else None
    chg_str = pct_str(chg24) if chg24 is not None else "n/a"
    lines.append(f"{i}. {name} ({sym}) — #{rank}, {price_str(price)}, 24h {chg_str}")
lines.append("")

if notable_dedup:
    lines.append("*Notable*")
    for c, t in notable_dedup[:4]:
        sym = c.get("symbol", "").upper()
        name = c.get("name", "")
        chg24 = c.get("price_change_percentage_24h_in_currency") or 0
        vol = c.get("total_volume") or 0
        tagstr = ", ".join(t)
        lines.append(
            f"• {sym}: {name} up {chg24:+.1f}% on {money_usd(vol)} volume — {tagstr}"
        )
    lines.append("")

msg = "\n".join(lines)
print("---- MESSAGE ----")
print(msg)
print("len:", len(msg))

with open(OUT_MD, "w") as f:
    f.write(msg + "\n")

# ---- log entry ----
winners_str = ", ".join(
    f"{c['symbol'].upper()} (+{c.get('price_change_percentage_24h_in_currency') or 0:.1f}%)"
    for c in winners
)
losers_str = ", ".join(
    f"{c['symbol'].upper()} ({c.get('price_change_percentage_24h_in_currency') or 0:+.1f}%)"
    for c in losers
)
trending_str = ", ".join(it["item"]["symbol"].upper() for it in trending_items[:7])
notable_str = (
    "; ".join(f"{c['symbol'].upper()} {', '.join(t)}" for c, t in notable_dedup)
    if notable_dedup
    else "none"
)

log_lines = [
    "### token-movers",
    f"- Mode: movers | Source: coingecko | Scope: global",
    f"- Var: <none>",
    f"- Pulse: Broad {'risk-on' if pos >= 60 else 'risk-off' if pos <= 40 else 'mixed'} "
    f"tape — {pos}/100 top coins green, median {med50:+.1f}% (top 50).",
    f"- Winners: {winners_str}",
    f"- Losers: {losers_str}",
    f"- Trending: {trending_str}",
    f"- Notable: {notable_str}",
    "",
]

LOG_OUT = "/home/runner/work/aeon/aeon/tmp/token-movers-log.md"
with open(LOG_OUT, "w") as f:
    f.write("\n".join(log_lines) + "\n")

print("---- LOG ----")
print("\n".join(log_lines))
