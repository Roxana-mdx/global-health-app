"""Data transfer objects: exactly what crosses the network.

They are part of the presentation layer and are built from the types of the
service layer. Clients depend on these field names, not on the domain types.
"""
from decimal import Decimal
from typing import Any

from pydantic import BaseModel

from app.domain import Correlation, IndicatorInfo, Option, Relationship, SlopeEstimate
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


class CorrelationResponse(BaseModel):
    coefficient: float
    p_value: float

    @classmethod
    def from_domain(cls, correlation: Correlation) -> "CorrelationResponse":
        return cls(coefficient=correlation.coefficient, p_value=correlation.p_value)


class SlopeResponse(BaseModel):
    value: float
    ci_low: float
    ci_high: float
    p_value: float

    @classmethod
    def from_domain(cls, slope: SlopeEstimate) -> "SlopeResponse":
        return cls(
            value=slope.value, ci_low=slope.ci_low, ci_high=slope.ci_high, p_value=slope.p_value
        )


class RelationshipResponse(BaseModel):
    x: IndicatorDetailResponse
    y: IndicatorDetailResponse
    control: IndicatorDetailResponse | None
    log10_codes: list[str]
    sexes: dict[str, str]  # indicator code -> the sex code that was averaged
    first_year: int
    last_year: int
    n: int
    pearson: CorrelationResponse
    spearman: CorrelationResponse
    intercept: float
    slope: SlopeResponse
    controlled_slope: SlopeResponse | None
    figure: dict[str, Any]  # a Plotly figure: {"data": [...], "layout": {...}}

    @classmethod
    def from_domain(
        cls, relationship: Relationship, figure: dict[str, Any]
    ) -> "RelationshipResponse":
        controlled = relationship.controlled_slope
        return cls(
            x=IndicatorDetailResponse.from_domain(relationship.x),
            y=IndicatorDetailResponse.from_domain(relationship.y),
            control=(
                IndicatorDetailResponse.from_domain(relationship.control)
                if relationship.control
                else None
            ),
            log10_codes=list(relationship.log10_codes),
            sexes={code: sex.value for code, sex in relationship.sexes},
            first_year=relationship.first_year,
            last_year=relationship.last_year,
            n=relationship.n,
            pearson=CorrelationResponse.from_domain(relationship.pearson),
            spearman=CorrelationResponse.from_domain(relationship.spearman),
            intercept=relationship.intercept,
            slope=SlopeResponse.from_domain(relationship.slope),
            controlled_slope=SlopeResponse.from_domain(controlled) if controlled else None,
            figure=figure,
        )


def _to_number(value: Decimal | None) -> float | None:
    """Pydantic would send a Decimal as a string; the chart needs a JSON number."""
    return float(value) if value is not None else None 