#!/usr/bin/env python3
"""Format the token movers notification."""
import json
from pathlib import Path

def format_currency(amount):
    """Format dollar amounts nicely."""
    if amount is None:
        return "N/A"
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
    if value is None:
        return "N/A"
    return f"+{value:.1f}%" if value > 0 else f"{value:.1f}%"

def format_price(price):
    """Format price with appropriate decimals."""
    if price is None:
        return "N/A"
    if price < 1:
        return f"${price:.6f}"
    else:
        return f"${price:.2f}"

def main():
    with open('/tmp/token-movers-output.json', 'r') as f:
        data = json.load(f)

    pulse = data['pulse']
    winners = data['winners'][:10]  # Top 10
    losers = data['losers'][:10]    # Bottom 10 (winners are sorted descending)
    trending = data['trending'][:7]

    # Filter out entries with None values
    winners = [w for w in winners if w.get('price') is not None]
    losers = [l for l in losers if l.get('price') is not None]

    # Build the notification
    lines = [
        f"# Token Movers — 2026-12-17",
        "",
        f"_{pulse}_",
        "",
        "## Top Winners (24h)",
    ]

    for coin in winners:
        tags = ' '.join(coin.get('tags', []))
        lines.append(
            f"1. {coin['symbol']} ({coin['name']}) — {format_price(coin['price'])} "
            f"{format_percentage(coin['price_change_24h'])} / 7d "
            f"{format_percentage(coin['price_change_7d'])} / 1h "
            f"{format_percentage(coin['price_change_1h'])}  •  "
            f"{format_currency(coin['volume'])} / #{coin['rank']}  {tags}"
        )

    lines.extend([
        "",
        "## Top Losers (24h)",
    ])

    for coin in losers:
        lines.append(
            f"1. {coin['symbol']} ({coin['name']}) — {format_price(coin['price'])} "
            f"{format_percentage(coin['price_change_24h'])} / 7d "
            f"{format_percentage(coin['price_change_7d'])} / 1h "
            f"{format_percentage(coin['price_change_1h'])}  •  "
            f"{format_currency(coin['volume'])} / #{coin['rank']}"
        )

    lines.extend([
        "",
        "## Trending",
    ])

    for coin in trending:
        lines.append(
            f"1. {coin['name']} ({coin['symbol']}) — #{coin['rank']}, {format_price(coin.get('price'))}, 24h {format_percentage(coin.get('price_change_24h', 0))}"
        )

    # Check for notable signals
    notable = []

    # Check for PUMP-RISK
    pump_risk = [w for w in winners if '[PUMP-RISK]' in w.get('tags', [])]
    if pump_risk:
        notable.append(f"• {pump_risk[0]['symbol']} {pump_risk[0]['name']}: {format_percentage(pump_risk[0]['price_change_24h'])} — PUMP-RISK extreme move on {format_currency(pump_risk[0]['market_cap'])} mcap")

    # Check for TRENDING+UP
    trending_up = [w for w in winners if '[TRENDING+UP]' in w.get('tags', [])]
    if trending_up:
        notable.append(f"• {trending_up[0]['symbol']} {trending_up[0]['name']}: trending + up with strong volume")

    # Check for BREAKOUT
    breakout = [w for w in winners if '[BREAKOUT]' in w.get('tags', [])]
    if breakout:
        notable.append(f"• {breakout[0]['symbol']} {breakout[0]['name']}: {format_percentage(breakout[0]['price_change_24h'])} 24h — BREAKOUT sustained move")

    if notable:
        lines.extend([
            "",
            "## Notable",
        ] + notable)

    lines.extend([
        "",
        f"*Total: {data['total_coins']} coins scanned, {data['green_coins']} green (baseline: {data['total_coins']//2})"
    ])

    # Save to file
    output = "\n".join(lines)
    with open('/tmp/token-movers-report.md', 'w') as f:
        f.write(output)

    print("Notification written to /tmp/token-movers-report.md")
    print("\n--- PREVIEW ---")
    print(output[:2000])

if __name__ == '__main__':
    main()
