from __future__ import annotations

from datetime import date, timedelta

try:
    import holidays as holidays_package
except ImportError:  # pragma: no cover - optional dependency in lightweight dev mode
    holidays_package = None


def portugal_holidays(years: range | list[int]) -> set[date]:
    years_list = list(years)
    if holidays_package is not None:
        return set(holidays_package.country_holidays("PT", years=years_list).keys())

    # Conservative fallback containing national fixed holidays used by the demo period.
    fixed = [(1, 1), (4, 25), (5, 1), (6, 10), (8, 15), (10, 5), (11, 1), (12, 1), (12, 8), (12, 25)]
    result = {date(year, month, day) for year in years_list for month, day in fixed}
    return result
