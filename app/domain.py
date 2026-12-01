"""Plain, read-only data types passed between the layers.

They keep SQLAlchemy rows out of the services and templates, and HTTP request
objects out of the services and repositories.
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from app.models import Sex


@dataclass(frozen=True)
class ObservationCriteria:
    """Filters for observations; ``None`` means "do not filter on this"."""

    country_iso3: str | None = None
    indicator_code: str | None = None
    region: str | None = None
    year_from: int | None = None
    year_to: int | None = None
    sex: Sex | None = None


@dataclass(frozen=True)
class ObservationListItem:
    """One entry of the observations list: an observation joined with its
    country and indicator details, ready to show."""

    country_name: str
    country_iso3: str
    region: str | None
    indicator_code: str
    indicator_name: str
    unit: str | None
    year: int
    sex: Sex
    value: Decimal | None


@dataclass(frozen=True)
class Option:
    """One choice of a drop-down list."""

    value: str
    label: str


@dataclass(frozen=True)
class FilterOptions:
    """All the lists of the filter form."""

    countries: tuple[Option, ...] = ()
    indicators: tuple[Option, ...] = ()
    regions: tuple[Option, ...] = ()


@dataclass(frozen=True)
class IndicatorInfo:
    """The indicator details a report needs."""

    code: str
    name: str
    unit: str | None


@dataclass(frozen=True)
class PeriodAverageQuery:
    """Request: the average of one indicator per period of years, for some countries."""

    indicator_code: str
    country_iso3s: tuple[str, ...]
    first_year: int
    last_year: int
    period_years: int


@dataclass(frozen=True)
class PeriodAverage:
    """One row of the result: the average of one country in one period."""

    country_iso3: str
    country_name: str
    period_start: int
    average: Decimal
    observation_count: int

 