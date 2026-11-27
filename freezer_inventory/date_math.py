"""Date math utilities for freezer inventory."""

from datetime import date, timedelta


DEFAULT_EXPIRATION_DAYS = 365


def calculate_expiration_date(purchase_date: date, expiration_days: int = DEFAULT_EXPIRATION_DAYS) -> date:
    """Calculate expiration date from purchase date and days until expiration."""
    return purchase_date + timedelta(days=expiration_days)


def days_until_expiration(expiration_date: date, reference_date: date | None = None) -> int:
    """Calculate days until expiration from reference date (default: today)."""
    ref = reference_date or date.today()
    return (expiration_date - ref).days


def is_expired(expiration_date: date, reference_date: date | None = None) -> bool:
    """Check if an item is expired as of reference date (default: today)."""
    return days_until_expiration(expiration_date, reference_date) < 0


def is_expiring_soon(
    expiration_date: date,
    days_ahead: int = 30,
    reference_date: date | None = None,
) -> bool:
    """Check if an item expires within the specified days ahead."""
    days_left = days_until_expiration(expiration_date, reference_date)
    return 0 <= days_left <= days_ahead


def parse_date(date_string: str) -> date:
    """Parse ISO format date string (YYYY-MM-DD)."""
    return date.fromisoformat(date_string)


def format_date(d: date) -> str:
    """Format date as ISO string (YYYY-MM-DD)."""
    return d.isoformat()