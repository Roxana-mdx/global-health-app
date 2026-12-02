"""Data transfer objects: exactly what crosses the network.

They are part of the presentation layer and are built from the types of the
service layer. Clients depend on these field names, not on the domain types.
"""
from decimal import Decimal

from pydantic import BaseModel

from app.domain import IndicatorInfo, Option
from app.services.period_average_service import (
    CountrySeries,
    Period,
    PeriodAverageReport,
)


class CountryResponse(BaseModel):
    iso3: str
    name: str

    @classmethod
    def from_option(cls, option: Option) -> "CountryResponse":
        return cls(iso3=option.value, name=option.label)


class IndicatorResponse(BaseModel):
    code: str
    name: str

    @classmethod
    def from_info(cls, info: IndicatorInfo) -> "IndicatorResponse":
        return cls(code=info.code, name=info.name)


class IndicatorDetailResponse(BaseModel):
    code: str
    name: str
    unit: str | None

    @classmethod
    def from_domain(cls, info: IndicatorInfo) -> "IndicatorDetailResponse":
        return cls(code=info.code, name=info.name, unit=info.unit)


class PeriodResponse(BaseModel):
    start: int
    end: int
    label: str

    @classmethod
    def from_domain(cls, period: Period) -> "PeriodResponse":
        return cls(start=period.start, end=period.end, label=period.label)


class CountrySeriesResponse(BaseModel):
    country_iso3: str
    country_name: str
    averages: list[float | None]

    @classmethod
    def from_domain(cls, series: CountrySeries) -> "CountrySeriesResponse":
        return cls(
            country_iso3=series.country_iso3,
            country_name=series.country_name,
            averages=[_to_number(a) for a in series.averages],
        )


class PeriodAveragesResponse(BaseModel):
    indicator: IndicatorDetailResponse
    periods: list[PeriodResponse]
    series: list[CountrySeriesResponse]

    @classmethod
    def from_domain(cls, report: PeriodAverageReport) -> "PeriodAveragesResponse":
        return cls(
            indicator=IndicatorDetailResponse.from_domain(report.indicator),
            periods=[PeriodResponse.from_domain(p) for p in report.periods],
            series=[CountrySeriesResponse.from_domain(s) for s in report.series],
        )


def _to_number(value: Decimal | None) -> float | None:
    """Pydantic would send a Decimal as a string; the chart needs a JSON number."""
    return float(value) if value is not None else None 