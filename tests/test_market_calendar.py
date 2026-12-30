from datetime import date, datetime, timedelta, timezone

import pytest

import market_calendar as mc


@pytest.fixture(autouse=True)
def no_shared_file(monkeypatch, tmp_path):
    monkeypatch.setenv("MARKET_HOLIDAYS_FILE", str(tmp_path / "missing.txt"))
    mc._file_cache.update(path=None, mtime=None, dates=frozenset())


def test_weekends_are_not_trading_days():
    assert not mc.is_trading_day(date(2027, 1, 2))   # Saturday
    assert not mc.is_trading_day(date(2027, 1, 3))   # Sunday


def test_nse_holidays_are_not_trading_days():
    assert not mc.is_trading_day(date(2026, 12, 25))  # Christmas, Friday
    assert not mc.is_trading_day(date(2027, 1, 26))   # Republic Day, Tuesday
    assert not mc.is_trading_day(date(2027, 10, 29))  # Diwali (muhurat only)


def test_normal_weekdays_are_trading_days():
    assert mc.is_trading_day(date(2026, 12, 31))
    assert mc.is_trading_day(date(2027, 1, 1))
    assert mc.is_trading_day(datetime(2027, 1, 25, 10, 0, tzinfo=timezone(timedelta(hours=5, minutes=30))))


def test_shared_file_adds_dates(tmp_path, monkeypatch):
    f = tmp_path / "nse_holidays.txt"
    f.write_text("# test\n2028-01-26  # Republic Day\nnot-a-date\n\n")
    monkeypatch.setenv("MARKET_HOLIDAYS_FILE", str(f))
    assert not mc.is_trading_day(date(2028, 1, 26))
    assert mc.is_trading_day(date(2028, 1, 27))
    assert not mc.is_trading_day(date(2027, 1, 26))   # built-in list still applies


def test_next_trading_day_skips_weekend_and_holiday():
    assert mc.next_trading_day(date(2027, 1, 22)) == date(2027, 1, 25)  # Fri -> Mon
    assert mc.next_trading_day(date(2027, 1, 25)) == date(2027, 1, 27)  # skips Jan 26
