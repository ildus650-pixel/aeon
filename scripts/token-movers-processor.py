#!/usr/bin/env python3
"""
Process CoinGecko market and trending data to extract movers.
"""
import json
import sys
from pathlib import Path

# Constants for filtering
STABLECOINS = {
    'tether', 'usd-coin', 'dai', 'first-digital-usd', 'usde', 'tusd', 'usdd',
    'pyusd', 'fdusd', 'paxg'
}
STABLECOIN_SYMBOLS = {s[:3].lower() for s in STABLECOINS}  # Take first 3 chars as symbol

def load_json(filepath):
    """Load and parse JSON file."""
    with open(filepath, 'r') as f:
        return json.load(f)

def is_stablecoin(symbol):
    """Check if symbol represents a stablecoin."""
    # Normalize: lowercase, take first 3 chars
    norm = symbol.lower()[:3]
    return norm in STABLECOIN_SYMBOLS or symbol.lower() in STABLECOINS

def format_currency(amount):
    """Format dollar amounts nicely."""
    if amount >= 1e9:
        return f"${amount/1e9:.2f}B"
    elif amount >= 1e6:
        return f"${amount/1e6:.2f}M"
    elif amount >= 1e3:
        return f"${amount/1e3:.2f}K"
    else:
        return f"${amount:.2f}"

def format_percentage(value):
    """Format percentage with sign."""
    return f"+{value:.1f}%" if value > 0 else f"{value:.1f}%"

def filter_and_rank(markets, volume_threshold=1_000_000):
    """Filter out stablecoins and illiquid tokens, then rank by 24h change."""
    filtered = []

    for coin in markets:
        symbol = coin.get('symbol', '').lower()
        name = coin.get('name', '').lower()

        # Skip stablecoins
        if is_stablecoin(symbol) or 'stablecoin' in name:
            continue

        # Skip illiquid tokens
        volume = coin.get('total_volume', 0)
        if volume < volume_threshold:
            continue

        # Skip coins without price change data
        price_change_24h = coin.get('price_change_percentage_24h')
        if price_change_24h is None:
            continue

        price_change_7d = coin.get('price_change_percentage_7d_in_currency', 0)

        # Skip if no 24h move (e.g., 0%)
        if price_change_24h == 0:
            continue

        coin_info = {
            'name': coin.get('name'),
            'symbol': coin.get('symbol').upper(),
            'rank': coin.get('market_cap_rank'),
            'price': coin.get('current_price'),
            'price_change_24h': price_change_24h,
            'price_change_7d': price_change_7d,
            'price_change_1h': coin.get('price_change_percentage_1h_in_currency', 0),
            'volume': coin.get('total_volume'),
            'market_cap': coin.get('market_cap')
        }

        filtered.append(coin_info)

    # Sort by 24h change
    filtered.sort(key=lambda x: x['price_change_24h'], reverse=True)

    return filtered

def extract_trending(trending_data):
    """Extract trending coins."""
    trending_coins = []

    for coin in trending_data.get('coins', []):
        item = coin.get('item', {})
        trending_coins.append({
            'name': item.get('name'),
            'symbol': item.get('symbol').upper(),
            'rank': item.get('market_cap_rank'),
            'price': item.get('current_price'),
            'price_change_24h': item.get('price_change_percentage_24h_in_currency')
        })

    return trending_coins

def generate_tags(coin, filtered_markets):
    """Generate tags for a coin based on thresholds."""
    tags = []

    # TRENDING+UP / TRENDING+DOWN
    trending_symbols = {t['symbol'].upper() for t in filtered_markets if t.get('symbol') == coin.get('symbol')}
    trending_coins = extract_trending(json.load(open('coingecko-trending.json', 'r')))

    trending_set = {t['symbol'].upper() for t in trending_coins}

    if coin.get('symbol').upper() in trending_set:
        if coin.get('price_change_24h', 0) > 0:
            tags.append('[TRENDING+UP]')
        else:
            tags.append('[TRENDING+DOWN]')

    # BREAKOUT
    if coin.get('price_change_24h', 0) > 15 and coin.get('price_change_7d', 0) > 25:
        tags.append('[BREAKOUT]')

    # FADE
    if coin.get('price_change_24h', 0) > 20 and coin.get('price_change_7d', 0) < 0:
        tags.append('[FADE]')

    # CAPITULATION
    volume = coin.get('volume', 0)
    mcap = coin.get('market_cap', 0)
    if coin.get('price_change_24h', 0) < -10 and volume > 0 and mcap > 0:
        volume_ratio = volume / mcap
        if volume_ratio > 0.25:  # Approximate threshold
            tags.append('[CAPITULATION]')

    # PUMP-RISK
    rank = coin.get('rank', 0)
    if rank > 150 and coin.get('price_change_24h', 0) > 30:
        tags.append('[PUMP-RISK]')

    # MICROCAP
    mcap = coin.get('market_cap', 0)
    if mcap < 50_000_000:
        tags.append('[MICROCAP]')

    # MAJOR
    rank = coin.get('rank', 0)
    if rank <= 20:
        tags.append('[MAJOR]')

    return tags

def main():
    # Load data
    markets = load_json('coingecko-markets.json')
    trending = load_json('coingecko-trending.json')

    # Filter and rank
    filtered = filter_and_rank(markets)
    top_winners = filtered[:10]
    top_losers = filtered[-10:]  # Already sorted descending, so last 10 are losers

    trending_coins = extract_trending(trending)

    # Compute market pulse
    total_coins = len(markets)
    green_coins = sum(1 for coin in markets if coin.get('price_change_percentage_24h') and coin.get('price_change_percentage_24h') > 0)
    top_50 = markets[:50]
    median_24h = sorted([c.get('price_change_percentage_24h') or 0 for c in top_50])[
        len(top_50) // 2
    ]

    # Build market pulse sentence
    if green_coins > total_coins // 2:
        tape_type = "risk-on"
    elif green_coins < total_coins // 3:
        tape_type = "risk-off"
    else:
        tape_type = "mixed"

    pulse = f"Broad {tape_type} — {green_coins}/{total_coins} top coins green, median {median_24h:+.1f}%"

    # Add tags to winners
    for coin in top_winners:
        tags = generate_tags(coin, filtered)
        coin['tags'] = tags

    # Build output
    output = {
        'pulse': pulse,
        'winners': top_winners,
        'losers': top_losers,
        'trending': trending_coins,
        'total_coins': total_coins,
        'green_coins': green_coins
    }

    # Save to output file
    with open('/tmp/token-movers-output.json', 'w') as f:
        json.dump(output, f, indent=2)

    print(f"Pulse: {pulse}")
    print(f"Winners: {[w['symbol'] for w in top_winners[:5]]}")
    print(f"Losers: {[l['symbol'] for l in top_losers[:5]]}")
    print(f"Trending: {[t['symbol'] for t in trending_coins[:5]]}")
    print(f"Total coins: {total_coins}, green: {green_coins}")
    print("Output written to /tmp/token-movers-output.json")

if __name__ == '__main__':
    main()
