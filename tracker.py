"""
Polymarket Odds Tracker
Fetch real-time odds, search markets, and track prediction market data
from Polymarket's public API.

Usage:
    python tracker.py search "iran ceasefire"
    python tracker.py top 20
    python tracker.py track "us-iran-ceasefire-april-30" --interval 60
"""
import sys
import io
import json
import time
import urllib.request
import urllib.parse
from datetime import datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

API_BASE = "https://gamma-api.polymarket.com"


def fetch_json(url):
    """Fetch JSON from a URL with error handling."""
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    try:
        with urllib.request.urlopen(req, timeout=15) as res:
            return json.loads(res.read().decode())
    except Exception as e:
        print(f"[ERROR] Failed to fetch {url}: {e}")
        return None


def search_markets(keyword, limit=20):
    """Search active Polymarket markets by keyword with full pagination."""
    keyword_lower = keyword.lower()
    words = keyword_lower.split()
    results = []
    offset = 0
    page_size = 500

    while True:
        url = f"{API_BASE}/markets?limit={page_size}&offset={offset}&active=true&closed=false"
        data = fetch_json(url)
        if not data:
            break

        for market in data:
            question = market.get("question", "").lower()
            slug = market.get("slug", "").lower()
            if any(w in question or w in slug for w in words):
                results.append(market)

        if len(data) < page_size:
            break
        offset += page_size

    results.sort(key=lambda m: float(m.get("volume", 0) or 0), reverse=True)
    return results[:limit]


def get_top_markets(limit=20):
    """Fetch top markets by volume."""
    url = f"{API_BASE}/markets?limit={limit}&active=true&closed=false&order=volumeNum&ascending=false"
    return fetch_json(url) or []


def get_market_by_slug(slug):
    """Fetch a specific market by its slug."""
    url = f"{API_BASE}/markets?slug={slug}"
    data = fetch_json(url)
    if data and len(data) > 0:
        return data[0]
    return None


def parse_odds(market):
    """Extract YES probability from a market."""
    try:
        prices = market.get("outcomePrices")
        if isinstance(prices, str):
            prices = json.loads(prices)
        if prices and len(prices) >= 1:
            return round(float(prices[0]) * 100, 1)
    except Exception:
        pass
    return None


def format_volume(vol):
    """Format volume to human-readable string."""
    try:
        v = float(vol)
        if v >= 1_000_000:
            return f"${v / 1_000_000:.1f}M"
        elif v >= 1_000:
            return f"${v / 1_000:.0f}K"
        else:
            return f"${v:.0f}"
    except Exception:
        return "N/A"


def display_markets(markets, title="Markets"):
    """Pretty-print market data."""
    if not markets:
        print("  No markets found.")
        return

    print(f"\n{'=' * 65}")
    print(f"  {title} ({len(markets)} results)")
    print(f"{'=' * 65}")

    for i, m in enumerate(markets, 1):
        question = m.get("question", "N/A")
        odds = parse_odds(m)
        volume = format_volume(m.get("volume", 0))
        end_date = m.get("endDate", "")[:10] if m.get("endDate") else "N/A"
        slug = m.get("slug", "")

        odds_str = f"{odds}% YES" if odds is not None else "N/A"

        print(f"\n  {i}. {question}")
        print(f"     Odds: {odds_str} | Volume: {volume} | Resolves: {end_date}")
        print(f"     Slug: {slug}")

    print(f"\n{'=' * 65}\n")


def track_market(slug, interval=60, duration=None):
    """Track a market's odds over time.

    Args:
        slug: Market slug to track
        interval: Seconds between checks (default: 60)
        duration: Total seconds to track (default: None = forever)
    """
    print(f"\n  Tracking: {slug}")
    print(f"  Interval: {interval}s")
    print(f"  Press Ctrl+C to stop\n")
    print(f"  {'Time':<22} {'Odds':>8}  {'Volume':>10}")
    print(f"  {'-' * 44}")

    start = time.time()
    prev_odds = None

    try:
        while True:
            market = get_market_by_slug(slug)
            if market:
                odds = parse_odds(market)
                volume = format_volume(market.get("volume", 0))
                now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

                change = ""
                if prev_odds is not None and odds is not None:
                    diff = odds - prev_odds
                    if diff > 0:
                        change = f"  (+{diff:.1f})"
                    elif diff < 0:
                        change = f"  ({diff:.1f})"

                odds_str = f"{odds}%" if odds is not None else "N/A"
                print(f"  {now}  {odds_str:>7} {volume:>10}{change}")
                prev_odds = odds
            else:
                print(f"  [WARN] Market not found: {slug}")

            if duration and (time.time() - start) >= duration:
                break

            time.sleep(interval)

    except KeyboardInterrupt:
        print(f"\n  Tracking stopped.")


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return

    command = sys.argv[1].lower()

    if command == "search":
        keyword = " ".join(sys.argv[2:]) if len(sys.argv) > 2 else "bitcoin"
        markets = search_markets(keyword)
        display_markets(markets, f"Search: '{keyword}'")

    elif command == "top":
        limit = int(sys.argv[2]) if len(sys.argv) > 2 else 20
        markets = get_top_markets(limit)
        display_markets(markets, f"Top {limit} Markets by Volume")

    elif command == "track":
        if len(sys.argv) < 3:
            print("Usage: python tracker.py track <slug> [--interval 60]")
            return
        slug = sys.argv[2]
        interval = 60
        if "--interval" in sys.argv:
            idx = sys.argv.index("--interval")
            if idx + 1 < len(sys.argv):
                interval = int(sys.argv[idx + 1])
        track_market(slug, interval)

    elif command == "odds":
        slug = sys.argv[2] if len(sys.argv) > 2 else None
        if not slug:
            print("Usage: python tracker.py odds <slug>")
            return
        market = get_market_by_slug(slug)
        if market:
            display_markets([market], f"Market: {slug}")
        else:
            print(f"  Market not found: {slug}")

    else:
        print(f"Unknown command: {command}")
        print(__doc__)


if __name__ == "__main__":
    main()
