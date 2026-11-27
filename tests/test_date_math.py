"""Tests for date math utilities."""

import pytest
from datetime import date, timedelta

from freezer_inventory.date_math import (
    DEFAULT_EXPIRATION_DAYS,
    calculate_expiration_date,
    days_until_expiration,
    is_expired,
    is_expiring_soon,
    parse_date,
    format_date,
)


class TestCalculateExpirationDate:
    """Tests for calculate_expiration_date function."""

    def test_default_expiration(self):
        """Test default 365-day expiration."""
        purchase = date(2026, 1, 15)
        expected = date(2027, 1, 15)
        assert calculate_expiration_date(purchase) == expected

    def test_custom_expiration_days(self):
        """Test custom expiration period."""
        purchase = date(2026, 6, 1)
        expected = date(2026, 9, 1)  # 92 days later
        assert calculate_expiration_date(purchase, 92) == expected

    def test_leap_year_expiration(self):
        """Test expiration across leap year boundary."""
        purchase = date(2024, 2, 1)  # 2024 is a leap year
        # 365 days from Feb 1, 2024 is Jan 31, 2025 (2024 has 366 days)
        expected = date(2025, 1, 31)
        assert calculate_expiration_date(purchase) == expected

    def test_short_expiration(self):
        """Test short expiration period (e.g., 30 days for prepared meals)."""
        purchase = date(2026, 11, 1)
        expected = date(2026, 12, 1)
        assert calculate_expiration_date(purchase, 30) == expected


class TestDaysUntilExpiration:
    """Tests for days_until_expiration function."""

    def test_future_expiration(self):
        """Test days until future expiration."""
        exp_date = date(2026, 12, 31)
        ref_date = date(2026, 11, 27)
        assert days_until_expiration(exp_date, ref_date) == 34

    def test_today_expiration(self):
        """Test expiration today returns 0."""
        exp_date = date(2026, 11, 27)
        ref_date = date(2026, 11, 27)
        assert days_until_expiration(exp_date, ref_date) == 0

    def test_past_expiration(self):
        """Test past expiration returns negative days."""
        exp_date = date(2026, 11, 1)
        ref_date = date(2026, 11, 27)
        assert days_until_expiration(exp_date, ref_date) == -26

    def test_uses_today_by_default(self):
        """Test that reference date defaults to today."""
        today = date.today()
        tomorrow = today + timedelta(days=1)
        assert days_until_expiration(tomorrow) == 1


class TestIsExpired:
    """Tests for is_expired function."""

    def test_expired_item(self):
        """Test item expired before reference date."""
        exp_date = date(2026, 11, 1)
        ref_date = date(2026, 11, 27)
        assert is_expired(exp_date, ref_date) is True

    def test_not_expired_today(self):
        """Test item expiring today is not expired."""
        exp_date = date(2026, 11, 27)
        ref_date = date(2026, 11, 27)
        assert is_expired(exp_date, ref_date) is False

    def test_not_expired_future(self):
        """Test item expiring in future is not expired."""
        exp_date = date(2026, 12, 31)
        ref_date = date(2026, 11, 27)
        assert is_expired(exp_date, ref_date) is False

    def test_uses_today_by_default(self):
        """Test that reference date defaults to today."""
        yesterday = date.today() - timedelta(days=1)
        assert is_expired(yesterday) is True


class TestIsExpiringSoon:
    """Tests for is_expiring_soon function."""

    def test_expiring_within_window(self):
        """Test item expiring within the alert window."""
        exp_date = date(2026, 12, 15)
        ref_date = date(2026, 11, 27)
        assert is_expiring_soon(exp_date, 30, ref_date) is True

    def test_expiring_today(self):
        """Test item expiring today counts as expiring soon."""
        exp_date = date(2026, 11, 27)
        ref_date = date(2026, 11, 27)
        assert is_expiring_soon(exp_date, 30, ref_date) is True

    def test_expiring_outside_window(self):
        """Test item expiring after the alert window."""
        exp_date = date(2027, 1, 15)
        ref_date = date(2026, 11, 27)
        assert is_expiring_soon(exp_date, 30, ref_date) is False

    def test_already_expired_not_expiring_soon(self):
        """Test already expired items don't count as expiring soon."""
        exp_date = date(2026, 11, 1)
        ref_date = date(2026, 11, 27)
        assert is_expiring_soon(exp_date, 30, ref_date) is False

    def test_custom_window(self):
        """Test custom alert window."""
        exp_date = date(2026, 12, 20)
        ref_date = date(2026, 11, 27)
        assert is_expiring_soon(exp_date, 60, ref_date) is True
        assert is_expiring_soon(exp_date, 20, ref_date) is False

    def test_uses_today_by_default(self):
        """Test that reference date defaults to today."""
        tomorrow = date.today() + timedelta(days=1)
        assert is_expiring_soon(tomorrow, 30) is True


class TestParseDate:
    """Tests for parse_date function."""

    def test_valid_iso_date(self):
        """Test parsing valid ISO format date."""
        assert parse_date("2026-11-27") == date(2026, 11, 27)

    def test_leap_year_date(self):
        """Test parsing leap year date."""
        assert parse_date("2024-02-29") == date(2024, 2, 29)

    def test_invalid_date_raises(self):
        """Test invalid date raises ValueError."""
        with pytest.raises(ValueError):
            parse_date("2026-13-01")

    def test_invalid_format_raises(self):
        """Test invalid format raises ValueError."""
        with pytest.raises(ValueError):
            parse_date("27-11-2026")


class TestFormatDate:
    """Tests for format_date function."""

    def test_format_date(self):
        """Test formatting date to ISO string."""
        assert format_date(date(2026, 11, 27)) == "2026-11-27"

    def test_format_leap_year(self):
        """Test formatting leap year date."""
        assert format_date(date(2024, 2, 29)) == "2024-02-29"

    def test_round_trip(self):
        """Test parse -> format round trip."""
        original = "2026-11-27"
        parsed = parse_date(original)
        formatted = format_date(parsed)
        assert formatted == original