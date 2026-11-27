# Freezer Inventory CLI

A simple, local-first command-line tool for home cooks to track freezer stock, purchase dates, and expiration alerts. No accounts, no cloud, no internet required — just a JSON file on your machine.

Built by [Asdale Dynamics, LLC](https://dylanasdale.github.io) — practical tools for everyday life.

## Features

- **Add items** with name, quantity, unit, purchase date, and custom expiration period
- **List inventory** with optional filters for expired or soon-to-expire items
- **Expiration alerts** — see what's expiring within N days
- **Remove items** by ID when used up
- **Local JSON storage** at `~/.freezer_inventory.json` (configurable)
- **Zero dependencies** — pure Python standard library
- **MIT licensed** — free to use, modify, and distribute

## Installation

```bash
# Clone and run directly (no install needed)
git clone <this-repo>
cd freezer-inventory-cli
python -m freezer_inventory --help

# Or install in development mode
pip install -e .
freezer --help
```

## Usage

```bash
# Add an item (expires in 365 days by default)
python -m freezer_inventory add "chicken breast" 5 lbs

# Add with custom purchase date and expiration (e.g., 90 days for prepared meals)
python -m freezer_inventory add "beef stew" 3 quarts --purchase-date 2026-11-01 --expires-in 90

# Add with notes
python -m freezer_inventory add "salmon fillets" 2 lbs --notes "wild caught, vacuum sealed"

# List all items
python -m freezer_inventory list

# List only expired items
python -m freezer_inventory list --expired

# List items expiring within 30 days (default)
python -m freezer_inventory list --expiring-soon

# List items expiring within 60 days
python -m freezer_inventory list --expiring-soon --days 60

# Show expiration alerts (items expiring within 30 days)
python -m freezer_inventory alerts

# Show alerts for 60 days ahead
python -m freezer_inventory alerts --days 60

# Show all expired items
python -m freezer_inventory expired

# Remove an item by ID
python -m freezer_inventory remove 3

# Use a custom storage file (e.g., on a shared network drive)
python -m freezer_inventory --storage /mnt/nas/freezer.json add "pork chops" 4 lbs
```

## Example Output

```
$ python -m freezer_inventory add "chicken breast" 5 lbs
Added: chicken breast — 5 lbs
  Purchase date: 2026-11-27
  Expiration date: 2027-11-27

$ python -m freezer_inventory list
Freezer Inventory
=================
  #1: chicken breast — 5 lbs (bought: 2026-11-27, expires: 2027-11-27)
  #2: beef stew — 3 quarts (bought: 2026-11-01, expires: 2027-01-30)
  #3: salmon fillets — 2 lbs (bought: 2026-11-27, expires: 2027-11-27) [EXPIRES IN 15 DAYS]

$ python -m freezer_inventory alerts
Expiration Alerts (within 30 days)
==================================
  #3: salmon fillets — 2 lbs (bought: 2026-11-27, expires: 2027-11-27) [EXPIRES IN 15 DAYS]
```

## Data Storage

Data is stored as JSON at `~/.freezer_inventory.json` by default:

```json
{
  "items": [
    {
      "id": 1,
      "name": "chicken breast",
      "quantity": 5,
      "unit": "lbs",
      "purchase_date": "2026-11-27",
      "expiration_date": "2027-11-27",
      "notes": "",
      "created_at": "2026-11-27T14:30:00.123456"
    }
  ]
}
```

You can back up, copy, or sync this file however you like.

## Running Tests

```bash
# Run all tests
python -m pytest tests/ -v

# Or with built-in unittest
python -m unittest discover tests -v
```

## License

MIT License — Copyright (c) 2026 Asdale Dynamics, LLC

See [LICENSE](LICENSE) for full text.