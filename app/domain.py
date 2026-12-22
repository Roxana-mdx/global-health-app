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

 


@dataclass(frozen=True)
class CountryValue:
    """The mean of one indicator for one country over a range of years."""

    country_iso3: str
    country_name: str
    region: str | None
    indicator_code: str
    value: float


@dataclass(frozen=True)
class RelationshipQuery:
    """Request: how does ``y`` go with ``x``, optionally at the same level of ``control``?"""

    x_code: str
    y_code: str
    first_year: int
    last_year: int
    control_code: str | None = None


@dataclass(frozen=True)
class Correlation:
    coefficient: float
    p_value: float


@dataclass(frozen=True)
class SlopeEstimate:
    """The change of y when x grows by one unit, with its 95% confidence interval."""

    value: float
    ci_low: float
    ci_high: float
    p_value: float


@dataclass(frozen=True)
class CountryPoint:
    """One country of the scatter plot (x and y as they are analysed, log10 included)."""

    country_iso3: str
    country_name: str
    region: str | None
    x: float
    y: float


@dataclass(frozen=True)
class Relationship:
    """The answer: correlations, the simple slope and, with a control, the controlled slope."""

    x: IndicatorInfo
    y: IndicatorInfo
    control: IndicatorInfo | None
    log10_codes: tuple[str, ...]  # indicators analysed as log10 of their values
    sexes: tuple[tuple[str, Sex], ...]  # the sex averaged for each indicator
    first_year: int
    last_year: int
    n: int
    pearson: Correlation
    spearman: Correlation
    intercept: float
    slope: SlopeEstimate
    controlled_slope: SlopeEstimate | None
    points: tuple[CountryPoint, ...]

