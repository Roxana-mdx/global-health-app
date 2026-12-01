"""Business rules for per-period averages.

The service validates the request, builds the periods and turns the rows of the
repository into one series per country. It knows nothing about HTTP: it raises
its own errors, and the controller decides which status code each one becomes.
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

from app.domain import IndicatorInfo, PeriodAverage, PeriodAverageQuery
from app.models import Sex
from app.repositories.period_average_repository import PeriodAverageRepository

DEFAULT_FIRST_YEAR = 1990
DEFAULT_LAST_YEAR = 2023
DEFAULT_PERIOD_YEARS = 5
MAX_COUNTRIES = 20


class UnknownIndicatorError(LookupError):
    """The indicator code does not exist."""


class InvalidQueryError(ValueError):
    """The request is well formed but its values make no sense."""


@dataclass(frozen=True)
class Period:
    start: int
    end: int
    label: str


@dataclass(frozen=True)
class CountrySeries:
    """One average per period, in the order of the periods; ``None`` = no data."""

    country_iso3: str
    country_name: str
    averages: tuple[Decimal | None, ...]


@dataclass(frozen=True)
class PeriodAverageReport:
    indicator: IndicatorInfo
    periods: tuple[Period, ...]
    series: tuple[CountrySeries, ...]


def _validate(query: PeriodAverageQuery) -> None:
    if query.period_years < 1:
        raise InvalidQueryError("period_years must be at least 1")
    if query.first_year > query.last_year:
        raise InvalidQueryError(
            f"first_year {query.first_year} is after last_year {query.last_year}"
        )
    if len(query.country_iso3s) > MAX_COUNTRIES:
        raise InvalidQueryError(f"at most {MAX_COUNTRIES} countries are allowed")


def _periods(query: PeriodAverageQuery) -> tuple[Period, ...]:
    """Cut the years into periods; the last one may be shorter."""
    periods = []
    for start in range(query.first_year, query.last_year + 1, query.period_years):
        end = min(start + query.period_years - 1, query.last_year)
        label = str(start) if start == end else f"{start}\u2013{end}"
        periods.append(Period(start, end, label))
    return tuple(periods)


def _round(value: Decimal) -> Decimal:
    """Two decimals, half up, as people round by hand."""
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def _series(
    periods: tuple[Period, ...], averages: list[PeriodAverage]
) -> tuple[CountrySeries, ...]:
    """One series per country; every series has one value per period."""
    position = {period.start: index for index, period in enumerate(periods)}
    names: dict[str, str] = {}
    values: dict[str, list[Decimal | None]] = {}
    for row in averages:  # the repository orders by country name
        names[row.country_iso3] = row.country_name
        slots = values.setdefault(row.country_iso3, [None] * len(periods))
        slots[position[row.period_start]] = _round(row.average)
    return tuple(
        CountrySeries(iso3, names[iso3], tuple(slots)) for iso3, slots in values.items()
    )


def _sex_to_average(available: tuple[Sex, ...]) -> Sex:
    """Both sexes when stored; otherwise the only sex the indicator has.

    A male and a female value must never count as two observations of the same
    year. The IHME indicators of this project are stored for females only.
    """
    if Sex.BOTH in available or len(available) != 1:
        return Sex.BOTH
    return available[0]


class PeriodAverageService:
    def __init__(self, repository: PeriodAverageRepository) -> None:
        self._repository = repository

    def get_report(self, query: PeriodAverageQuery) -> PeriodAverageReport:
        _validate(query)
        indicator = self._repository.find_indicator(query.indicator_code)
        if indicator is None:
            raise UnknownIndicatorError(f"unknown indicator {query.indicator_code!r}")

        periods = _periods(query)
        sex = _sex_to_average(self._repository.sexes_of_indicator(query.indicator_code))
        averages = self._repository.average_by_period(query, sex=sex)
        return PeriodAverageReport(
            indicator=indicator, periods=periods, series=_series(periods, averages)
        )