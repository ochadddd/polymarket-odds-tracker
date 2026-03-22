# Polymarket Odds Tracker

A lightweight Python CLI tool to fetch real-time odds, search markets, and track prediction market data from [Polymarket](https://polymarket.com).

No API key required — uses Polymarket's public API.

## Features

- **Search** markets by keyword (full pagination)
- **Track** a market's odds in real-time with configurable intervals
- **Top markets** by trading volume
- **Quick odds** lookup for any market by slug
- Zero dependencies (stdlib only)

## Usage

```bash
# Search markets
python tracker.py search "bitcoin"
python tracker.py search "iran ceasefire"

# Top markets by volume
python tracker.py top 20

# Get current odds for a specific market
python tracker.py odds "bitcoin-above-100k-2026"

# Track odds over time (checks every 60s)
python tracker.py track "us-iran-ceasefire-april-30" --interval 60
```

## Example Output

```
=================================================================
  Search: 'bitcoin' (5 results)
=================================================================

  1. Will Bitcoin hit $150K by June 2026?
     Odds: 42.5% YES | Volume: $18.2M | Resolves: 2026-06-30
     Slug: bitcoin-150k-june-2026

  2. Will Bitcoin drop below $50K in 2026?
     Odds: 8.3% YES | Volume: $5.1M | Resolves: 2026-12-31
     Slug: bitcoin-below-50k-2026
=================================================================
```

## Real-time Tracking

```
  Tracking: us-iran-ceasefire-april-30
  Interval: 60s
  Press Ctrl+C to stop

  Time                    Odds     Volume
  --------------------------------------------
  2026-03-22 10:00:00    33.2%      $3.6M
  2026-03-22 10:01:00    33.5%      $3.6M  (+0.3)
  2026-03-22 10:02:00    32.8%      $3.7M  (-0.7)
```

## Requirements

- Python 3.7+
- No external dependencies

## License

MIT
