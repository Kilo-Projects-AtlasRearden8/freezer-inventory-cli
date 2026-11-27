"""Freezer Inventory CLI - Track freezer stock, purchase dates, and expiration alerts."""

import json
import sys
from datetime import date, datetime
from pathlib import Path
from typing import Any

from .date_math import (
    DEFAULT_EXPIRATION_DAYS,
    calculate_expiration_date,
    days_until_expiration,
    is_expired,
    is_expiring_soon,
)


DEFAULT_STORAGE_PATH = Path.home() / ".freezer_inventory.json"


class FreezerInventory:
    """Manages freezer inventory with local JSON storage."""

    def __init__(self, storage_path: Path | None = None):
        self.storage_path = storage_path or DEFAULT_STORAGE_PATH
        self._data: dict[str, Any] = {"items": []}
        self.load()

    def load(self) -> None:
        """Load inventory from JSON file."""
        if self.storage_path.exists():
            try:
                with open(self.storage_path, "r", encoding="utf-8") as f:
                    self._data = json.load(f)
            except (json.JSONDecodeError, OSError):
                self._data = {"items": []}
        else:
            self._data = {"items": []}

    def save(self) -> None:
        """Save inventory to JSON file."""
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.storage_path, "w", encoding="utf-8") as f:
            json.dump(self._data, f, indent=2, default=str)

    def add_item(
        self,
        name: str,
        quantity: float,
        unit: str,
        purchase_date: date | None = None,
        expiration_days: int = DEFAULT_EXPIRATION_DAYS,
        notes: str = "",
    ) -> dict[str, Any]:
        """Add an item to the freezer inventory."""
        purchase = purchase_date or date.today()
        expiration = calculate_expiration_date(purchase, expiration_days)

        item = {
            "id": len(self._data["items"]) + 1,
            "name": name,
            "quantity": quantity,
            "unit": unit,
            "purchase_date": purchase.isoformat(),
            "expiration_date": expiration.isoformat(),
            "notes": notes,
            "created_at": datetime.now().isoformat(),
        }
        self._data["items"].append(item)
        self.save()
        return item

    def list_items(self, show_expired: bool = False, show_expiring_soon: bool = False, days_soon: int = 30) -> list[dict[str, Any]]:
        """List all items, optionally filtered."""
        items = self._data["items"]
        today = date.today()

        filtered = []
        for item in items:
            exp_date = date.fromisoformat(item["expiration_date"])
            item_expired = is_expired(exp_date, today)
            item_expiring_soon = is_expiring_soon(exp_date, days_soon, today)

            if show_expired and not item_expired:
                continue
            if show_expiring_soon and not item_expiring_soon:
                continue
            if not show_expired and not show_expiring_soon and (item_expired or item_expiring_soon):
                continue

            item_copy = item.copy()
            item_copy["days_until_expiration"] = days_until_expiration(exp_date, today)
            item_copy["is_expired"] = item_expired
            item_copy["is_expiring_soon"] = item_expiring_soon
            filtered.append(item_copy)

        return filtered

    def remove_item(self, item_id: int) -> bool:
        """Remove an item by ID."""
        original_len = len(self._data["items"])
        self._data["items"] = [item for item in self._data["items"] if item["id"] != item_id]
        if len(self._data["items"]) < original_len:
            self._reassign_ids()
            self.save()
            return True
        return False

    def _reassign_ids(self) -> None:
        """Reassign sequential IDs after removal."""
        for idx, item in enumerate(self._data["items"], 1):
            item["id"] = idx

    def get_expiration_alerts(self, days_ahead: int = 30) -> list[dict[str, Any]]:
        """Get items expiring within the specified days."""
        return self.list_items(show_expiring_soon=True, days_soon=days_ahead)

    def get_expired_items(self) -> list[dict[str, Any]]:
        """Get all expired items."""
        return self.list_items(show_expired=True)


def format_item(item: dict[str, Any]) -> str:
    """Format an item for display."""
    status = ""
    if item.get("is_expired"):
        status = " [EXPIRED]"
    elif item.get("is_expiring_soon"):
        status = f" [EXPIRES IN {item['days_until_expiration']} DAYS]"

    return (
        f"  #{item['id']}: {item['name']} — {item['quantity']} {item['unit']}"
        f" (bought: {item['purchase_date']}, expires: {item['expiration_date']}){status}"
    )


def print_items(items: list[dict[str, Any]], title: str) -> None:
    """Print a list of items with a title."""
    print(f"\n{title}")
    print("=" * len(title))
    if not items:
        print("  (none)")
        return
    for item in items:
        print(format_item(item))


def main() -> int:
    """Main CLI entry point."""
    import argparse

    parser = argparse.ArgumentParser(
        prog="freezer",
        description="Track freezer stock, purchase dates, and expiration alerts with local JSON storage.",
    )
    parser.add_argument(
        "--storage",
        type=Path,
        default=DEFAULT_STORAGE_PATH,
        help=f"Path to JSON storage file (default: {DEFAULT_STORAGE_PATH})",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    # Add command
    add_parser = subparsers.add_parser("add", help="Add an item to the freezer")
    add_parser.add_argument("name", help="Item name (e.g., 'chicken breast')")
    add_parser.add_argument("quantity", type=float, help="Quantity (e.g., 2.5)")
    add_parser.add_argument("unit", help="Unit (e.g., lbs, kg, pieces)")
    add_parser.add_argument(
        "--purchase-date",
        type=lambda s: date.fromisoformat(s),
        help="Purchase date in YYYY-MM-DD format (default: today)",
    )
    add_parser.add_argument(
        "--expires-in",
        type=int,
        default=DEFAULT_EXPIRATION_DAYS,
        help=f"Days until expiration (default: {DEFAULT_EXPIRATION_DAYS})",
    )
    add_parser.add_argument("--notes", default="", help="Optional notes")

    # List command
    list_parser = subparsers.add_parser("list", help="List all items")
    list_parser.add_argument("--expired", action="store_true", help="Show only expired items")
    list_parser.add_argument("--expiring-soon", action="store_true", help="Show items expiring within 30 days")
    list_parser.add_argument("--days", type=int, default=30, help="Days ahead for --expiring-soon (default: 30)")

    # Remove command
    remove_parser = subparsers.add_parser("remove", help="Remove an item by ID")
    remove_parser.add_argument("id", type=int, help="Item ID to remove")

    # Alerts command
    alerts_parser = subparsers.add_parser("alerts", help="Show expiration alerts")
    alerts_parser.add_argument("--days", type=int, default=30, help="Days ahead to check (default: 30)")

    # Expired command
    subparsers.add_parser("expired", help="Show all expired items")

    args = parser.parse_args()

    inventory = FreezerInventory(args.storage)

    if args.command == "add":
        item = inventory.add_item(
            name=args.name,
            quantity=args.quantity,
            unit=args.unit,
            purchase_date=args.purchase_date,
            expiration_days=args.expires_in,
            notes=args.notes,
        )
        print(f"Added: {item['name']} — {item['quantity']} {item['unit']}")
        print(f"  Purchase date: {item['purchase_date']}")
        print(f"  Expiration date: {item['expiration_date']}")
        if item["notes"]:
            print(f"  Notes: {item['notes']}")

    elif args.command == "list":
        items = inventory.list_items(
            show_expired=args.expired,
            show_expiring_soon=args.expiring_soon,
            days_soon=args.days,
        )
        title = "Freezer Inventory"
        if args.expired:
            title = "Expired Items"
        elif args.expiring_soon:
            title = f"Items Expiring Within {args.days} Days"
        print_items(items, title)

    elif args.command == "remove":
        if inventory.remove_item(args.id):
            print(f"Removed item #{args.id}")
        else:
            print(f"Item #{args.id} not found", file=sys.stderr)
            return 1

    elif args.command == "alerts":
        items = inventory.get_expiration_alerts(args.days)
        print_items(items, f"Expiration Alerts (within {args.days} days)")

    elif args.command == "expired":
        items = inventory.get_expired_items()
        print_items(items, "Expired Items")

    return 0


if __name__ == "__main__":
    sys.exit(main())