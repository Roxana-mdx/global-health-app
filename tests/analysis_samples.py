"""A prepared Relationship for the figure and API tests."""
from __future__ import annotations

from dataclasses import replace

from app.domain import (
    Correlation,
    CountryPoint,
    IndicatorInfo,
    Relationship,
    SlopeEstimate,
)
from app.models import Sex

HEALTH = IndicatorInfo("SH.XPD.CHEX.GD.ZS", "Current health expenditure", "% of GDP")
ENDO = IndicatorInfo("ENDO_PREV_ASR", "Endometriosis prevalence", "per 100,000")
GDP = IndicatorInfo("NY.GDP.PCAP.CD", "GDP per capita", "current US$")

RELATIONSHIP = Relationship(
    x=HEALTH,
    y=ENDO,
    control=GDP,
    log10_codes=(GDP.code,),
    sexes=((HEALTH.code, Sex.BOTH), (ENDO.code, Sex.FEMALE), (GDP.code, Sex.BOTH)),
    first_year=2015,
    last_year=2019,
    n=3,
    pearson=Correlation(0.5, 0.01),
    spearman=Correlation(0.4, 0.02),
    intercept=1.0,
    slope=SlopeEstimate(2.0, 1.0, 3.0, 0.001),
    controlled_slope=SlopeEstimate(0.1, -0.2, 0.4, 0.6),
    points=(
        CountryPoint("ROU", "Romania", "Europe & Central Asia", 5.0, 11.0),
        CountryPoint("FRA", "France", "Europe & Central Asia", 11.0, 23.0),
        CountryPoint("BRA", "Brazil", "Latin America & Caribbean", 9.0, 19.0),
    ),
)


def make_relationship(**changes) -> Relationship:
    return replace(RELATIONSHIP, **changes)
