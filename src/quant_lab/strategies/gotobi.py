"""Q001 in-sample schedule. This module has no market-data input."""
from datetime import date, datetime, time, timedelta

from audit_history import CAL, JST, calendar, dates
from ..backtesting.replay import Order

FIRST, STOP = date(2020, 1, 1), date(2025, 1, 1)
DAY = timedelta(days=1)


def variations(day, group, cfg):
    if not FIRST <= day < STOP:
        raise ValueError("Outside in-sample")
    fixing = datetime.combine(day, cfg["fix"], JST)
    for hour in cfg["long"]["entry_hours"]:
        previous = hour in cfg["long"]["previous_day_hours"]
        entry = datetime.combine(day - previous * DAY, time(hour), JST)
        yield Order(day, group, f"A{hour:02}", "long", entry, fixing)
    for hour in cfg["short"]["exit_hours"]:
        end = datetime.combine(day, time(hour), JST)
        yield Order(day, group, f"B{hour:02}", "short", fixing, end)


def schedule(cfg):
    holidays = {date.fromisoformat(s) for s in (CAL/"japan-2020-2024.txt").read_text().splitlines()}
    events = list(calendar())
    excluded = {d for _, d, reason, _ in events if reason == "friday_conflict"}
    targets = {d for _, d, _, keep in events if keep}
    if len(targets) != 342 or len(events) != 355 or targets & (excluded | holidays):
        raise ValueError("Changed Gotobi calendar")
    for day in dates(FIRST, STOP - DAY):
        if day.weekday() < 5 and day not in holidays | excluded:
            yield from variations(day, "gotobi" if day in targets else "control", cfg)
