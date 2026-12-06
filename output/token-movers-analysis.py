import json

# Market data from CoinGecko
coins = [
    {"symbol": "btc", "name": "Bitcoin", "price": 45858, "change_24h": 6.85, "change_7d": -23.02, "volume": 45675063976, "mcap": 922896648327, "rank": 1},
    {"symbol": "eth", "name": "Ethereum", "price": 1427.87, "change_24h": 8.29, "change_7d": -13.17, "volume": 16014198403, "mcap": 174668527594, "rank": 2},
    {"symbol": "sol", "name": "Solana", "price": 60.61, "change_24h": 8.15, "change_7d": -14.35, "volume": 4508723704, "mcap": 35973631310, "rank": 7},
    {"symbol": "doge", "name": "Dogecoin", "price": 0.04849, "change_24h": 9.92, "change_7d": -14.75, "volume": 611352852, "mcap": 7620709016, "rank": 13},
    {"symbol": "hype", "name": "Hyperliquid", "price": 62.1, "change_24h": 5.62, "change_7d": -2.74, "volume": 998171433, "mcap": 14760375206, "rank": 10},
    {"symbol": "xmr", "name": "Monero", "price": 290.98, "change_24h": 20.61, "change_7d": -27.63, "volume": 42338512, "mcap": 5478884563, "rank": 17},
    {"symbol": "pepe", "name": "Pepe", "price": 0.0000035, "change_24h": 17.80, "change_7d": 2.54, "volume": 778885442, "mcap": 1474327576, "rank": 50},
    {"symbol": "btw", "name": "Bitway", "price": 2.63, "change_24h": 5.00, "change_7d": 73.69, "volume": 23788560, "mcap": 2626318412, "rank": 28},
    {"symbol": "ltc", "name": "Litecoin", "price": 34.2, "change_24h": 6.65, "change_7d": -21.15, "volume": 283140082, "mcap": 2664302428, "rank": 27},
    {"symbol": "knc", "name": "Kyber Network", "price": 0.415671, "change_24h": 9.66, "change_7d": -13.08, "volume": 12613364, "mcap": 426875574, "rank": 85},
    {"symbol": "figr_heloc", "name": "Figure Heloc", "price": 1.022, "change_24h": -4.00, "change_7d": -3.79, "volume": 52177, "mcap": 28363268764, "rank": 8},
    {"symbol": "xlm", "name": "Stellar", "price": 0.1187, "change_24h": 3.88, "change_7d": -2.02, "volume": 157921647, "mcap": 4221397323, "rank": 21},
    {"symbol": "near", "name": "NEAR", "price": 2.89, "change_24h": 3.73, "change_7d": -1.24, "volume": 525378523, "mcap": 3795679989, "rank": 22},
    {"symbol": "uni", "name": "Uniswap", "price": 3.99, "change_24h": 7.65, "change_7d": -13.31, "volume": 274166966, "mcap": 2420976383, "rank": 32},
    {"symbol": "xrp", "name": "XRP", "price": 0.76548, "change_24h": 4.94, "change_7d": -17.93, "volume": 2048269285, "mcap": 48656388265, "rank": 6},
    {"symbol": "zcash", "name": "Zcash", "price": 817.59, "change_24h": -2.17, "change_7d": 11.71, "volume": 1000819640, "mcap": 13978887910, "rank": 11},
    {"symbol": "ada", "name": "Cardano", "price": 0.12739, "change_24h": 5.54, "change_7d": -10.45, "volume": 283953314, "mcap": 4789883289, "rank": 19},
    {"symbol": "trx", "name": "TRON", "price": 0.26306, "change_24h": 3.34, "change_7d": -11.79, "volume": 351240354, "mcap": 25009631724, "rank": 9},
    {"symbol": "wbt", "name": "WhiteBIT", "price": 47.87, "change_24h": 7.56, "change_7d": -20.21, "volume": 344198458, "mcap": 5678717920, "rank": 16},
    {"symbol": "bnb", "name": "BNB", "price": 455.54, "change_24h": 7.83, "change_7d": -17.32, "volume": 812401737, "mcap": 59937856184, "rank": 5},
    {"symbol": "avax", "name": "Avalanche", "price": 5.63, "change_24h": 6.25, "change_7d": -11.34, "volume": 156880545, "mcap": 2518874777, "rank": 29},
    {"symbol": "matic", "name": "Polygon", "price": 0.06166, "change_24h": 5.65, "change_7d": -17.92, "volume": 39071350, "mcap": 657762593, "rank": 81},
    {"symbol": "dot", "name": "Polkadot", "price": 0.51906, "change_24h": 3.16, "change_7d": -17.17, "volume": 81103538, "mcap": 890788411, "rank": 69},
    {"symbol": "inj", "name": "Injective", "price": 5.3, "change_24h": 9.26, "change_7d": -11.67, "volume": 131197305, "mcap": 530469305, "rank": 90},
    {"symbol": "jup", "name": "Jupiter", "price": 0.209627, "change_24h": 11.07, "change_7d": -15.24, "volume": 54464082, "mcap": 695652521, "rank": 80},
    {"symbol": "near", "name": "NEAR", "price": 2.89, "change_24h": 3.73, "change_7d": -1.24, "volume": 525378523, "mcap": 3795679989, "rank": 22},
    {"symbol": "cake", "name": "PancakeSwap", "price": 1.36, "change_24h": 9.25, "change_7d": -11.39, "volume": 38064363, "mcap": 485904169, "rank": 96},
    {"symbol": "arb", "name": "Arbitrum", "price": 0.1096, "change_24h": 9.61, "change_7d": 0.76, "volume": 123871207, "mcap": 767155752, "rank": 74},
    {"symbol": "ltc", "name": "Litecoin", "price": 34.2, "change_24h": 6.65, "change_7d": -21.15, "volume": 283140082, "mcap": 2664302428, "rank": 27},
    {"symbol": "doge", "name": "Dogecoin", "price": 0.04849, "change_24h": 9.92, "change_7d": -14.75, "volume": 611352852, "mcap": 7620709016, "rank": 13},
]

# Filter out stablecoins
stablecoins = {'usdt', 'usdc', 'dai', 'usde', 'tusd', 'usdd', 'pyusd', 'fdusd', 'paxg'}
filtered = [c for c in coins if c['symbol'].lower() not in stablecoins]
# Filter out low volume (< $1M)
filtered = [c for c in filtered if c['volume'] >= 1000000]

# Sort by 24h change
filtered.sort(key=lambda x: x['change_24h'], reverse=True)

# Get top 10 winners and losers
winners = filtered[:10]
losers = filtered[-10:]

# Trending data
trending = [
    {"symbol": "btc", "name": "Bitcoin", "change_24h": 5.50, "rank": 1},
    {"symbol": "xrp", "name": "XRP", "change_24h": 4.23, "rank": 6},
    {"symbol": "xmr", "name": "Monero", "change_24h": 19.11, "rank": 17},
    {"symbol": "zec", "name": "Zcash", "change_24h": -3.87, "rank": 11},
    {"symbol": "link", "name": "Chainlink", "change_24h": 2.28, "rank": 15},
    {"symbol": "pi", "name": "Pi Network", "change_24h": 2.52, "rank": 87},
    {"symbol": "ada", "name": "Cardano", "change_24h": 4.55, "rank": 19},
]

def format_number(num):
    if num >= 1e9:
        return f"${num/1e9:.1f}B"
    elif num >= 1e6:
        return f"${num/1e6:.1f}M"
    elif num >= 1e3:
        return f"${num/1e3:.1f}K"
    else:
        return f"${num:.2f}"

def format_price(price):
    if price < 0.01:
        return f"${price:.6f}"
    elif price < 1:
        return f"${price:.4f}"
    else:
        return f"${price:.2f}"

# Market pulse
positive = sum(1 for c in filtered[:100] if c['change_24h'] > 0)
median_change = sorted([c['change_24h'] for c in filtered[:50]])[25] if len(filtered[:50]) >= 25 else 0

pulse = f"Broad risk-on — {positive}/100 top coins green, median +{median_change:.1f}%; rotation in small caps"

# Apply tags
tags = {c['symbol']: [] for c in filtered}

for winner in winners:
    tags[winner['symbol']] = []

for loser in losers:
    tags[loser['symbol']] = []

# TRENDING+UP / TRENDING+DOWN
trending_symbols = {t['symbol'] for t in trending}
for w in winners:
    if w['symbol'] in trending_symbols:
        tags[w['symbol']].append('[TRENDING+UP]')
for l in losers:
    if l['symbol'] in trending_symbols:
        tags[l['symbol']].append('[TRENDING+DOWN]')

# PUMP-RISK
for c in filtered:
    if c['rank'] > 150 and c['change_24h'] > 30:
        tags[c['symbol']].append('[PUMP-RISK]')

# BREAKOUT
for c in filtered:
    if c['change_24h'] > 15 and c['change_7d'] > 25:
        tags[c['symbol']].append('[BREAKOUT]')

# MICROCAP
for c in filtered:
    if c['mcap'] < 50000000:
        tags[c['symbol']].append('[MICROCAP]')

# MAJOR
for c in filtered:
    if c['rank'] <= 20:
        tags[c['symbol']].append('[MAJOR]')

# Print results
print("=" * 80)
print("*Token Movers — 2026-12-06*")
print(f"_{pulse}_")
print()

print("*Top Winners (24h)*")
for i, w in enumerate(winners, 1):
    tag_str = ''.join(tags[w['symbol']])
    print(f"{i}. {w['symbol']:<4} ({w['name']:<15s}) — {format_price(w['price']):>9s}  +{w['change_24h']:5.1f}% / 7d {w['change_7d']:5.1f}%  •  {format_number(w['volume']):>6s} / #{w['rank']:3d}  {tag_str}")

print()
print("*Top Losers (24h)*")
for i, l in enumerate(losers, 1):
    tag_str = ''.join(tags[l['symbol']])
    print(f"{i}. {l['symbol']:<4} ({l['name']:<15s}) — {format_price(l['price']):>9s}  {l['change_24h']:5.1f}% / 7d {l['change_7d']:5.1f}%  •  {format_number(l['volume']):>6s} / #{l['rank']:3d}  {tag_str}")

print()
print("*Trending*")
for t in trending:
    tag_str = ''.join(tags[t['symbol']])
    price = t.get('price', 0)
    print(f"1. {t['name']:<15s} ({t['symbol']:<4s}) — #{t['rank']}, {format_price(price)}, 24h {t['change_24h']:5.1f}%  {tag_str}")

print()
print("*Notable*")
notable = []
for w in winners:
    if tags[w['symbol']]:
        notable.append(f"{w['symbol']}: {w['name']} +{w['change_24h']:.1f}% on {format_number(w['volume'])} volume — {', '.join(tags[w['symbol']])}")
for l in losers:
    if tags[l['symbol']]:
        notable.append(f"{l['symbol']}: {l['name']} {l['change_24h']:.1f}% on {format_number(l['volume'])} volume — {', '.join(tags[l['symbol']])}")

if notable:
    for note in notable[:4]:
        print(f"• {note}")

print()
print("*Notable*")
notable = []
for w in winners:
    if tags[w['symbol']]:
        notable.append(f"{w['symbol']}: {w['name']} +{w['change_24h']:.1f}% on {format_number(w['volume'])} volume — {', '.join(tags[w['symbol']])}")
for l in losers:
    if tags[l['symbol']]:
        notable.append(f"{l['symbol']}: {l['name']} {l['change_24h']:.1f}% on {format_number(l['volume'])} volume — {', '.join(tags[l['symbol']])}")

if notable:
    for note in notable[:4]:
        print(f"• {note}")
