"""The rules of the period-average service, with a fake repository in memory."""
from __future__ import annotations

from decimal import Decimal

import pytest

from app.domain import IndicatorInfo, PeriodAverage, PeriodAverageQuery
from app.models import Sex
from app.services.period_average_service import (
    MAX_COUNTRIES,
    InvalidQueryError,
    PeriodAverageService,
    UnknownIndicatorError,
)

INDICATOR = IndicatorInfo("SH.XPD.CHEX.GD.ZS", "Current health expenditure", "% of GDP")


class FakeRepository:
    """Gives prepared rows and records how it was called."""

    def __init__(self, rows=(), sexes=(Sex.BOTH,), indicator=INDICATOR) -> None:
        self.rows = list(rows)
        self.sexes = sexes
        self.indicator = indicator
        self.average_calls: list[tuple[PeriodAverageQuery, Sex]] = []

    def find_indicator(self, code):
        return self.indicator

    def sexes_of_indicator(self, code):
        return self.sexes

    def average_by_period(self, query, *, sex):
        self.average_calls.append((query, sex))
        return self.rows


def make_query(**changes) -> PeriodAverageQuery:
    values = dict(
        indicator_code=INDICATOR.code,
        country_iso3s=("ROU",),
        first_year=2000,
        last_year=2023,
        period_years=5,
    )
    return PeriodAverageQuery(**{**values, **changes})


def row(iso3: str, name: str, start: int, average: str) -> PeriodAverage:
    return PeriodAverage(iso3, name, start, Decimal(average), observation_count=1)


def test_the_last_period_may_be_shorter() -> None:
    report = PeriodAverageService(FakeRepository()).get_report(make_query())

    assert [p.label for p in report.periods] == [
        "2000\u20132004", "2005\u20132009", "2010\u20132014", "2015\u20132019", "2020\u20132023",
    ]
    assert (report.periods[-1].start, report.periods[-1].end) == (2020, 2023)


def test_a_period_of_one_year_is_labelled_with_that_year() -> None:
    report = PeriodAverageService(FakeRepository()).get_report(
        make_query(first_year=2015, last_year=2020)
    )

    assert [p.label for p in report.periods] == ["2015\u20132019", "2020"]


def test_every_series_has_one_value_per_period_and_none_for_gaps() -> None:
    repository = FakeRepository(
        rows=[row("ROU", "Romania", 2000, "71.01"), row("ROU", "Romania", 2010, "74.37")]
    )

    report = PeriodAverageService(repository).get_report(make_query())

    (series,) = report.series
    assert series.country_iso3 == "ROU"
    assert series.averages == (Decimal("71.01"), None, Decimal("74.37"), None, None)


def test_countries_keep_the_order_of_the_repository() -> None:
    repository = FakeRepository(
        rows=[row("FRA", "France", 2000, "79.49"), row("ROU", "Romania", 2000, "71.01")]
    )

    report = PeriodAverageService(repository).get_report(
        make_query(country_iso3s=("ROU", "FRA"))
    )

    assert [s.country_name for s in report.series] == ["France", "Romania"]


@pytest.mark.parametrize(
    ("raw", "rounded"),
    [("71.005", "71.01"), ("2.675", "2.68"), ("74.374", "74.37"), ("5", "5.00")],
)
def test_averages_are_rounded_half_up_to_two_decimals(raw: str, rounded: str) -> None:
    repository = FakeRepository(rows=[row("ROU", "Romania", 2000, raw)])

    report = PeriodAverageService(repository).get_report(make_query())

    assert report.series[0].averages[0] == Decimal(rounded)


@pytest.mark.parametrize(
    "changes",
    [
        {"period_years": 0},
        {"first_year": 2010, "last_year": 2009},
        {"country_iso3s": tuple(f"C{i:02d}" for i in range(MAX_COUNTRIES + 1))},
    ],
    ids=["period_years=0", "first_year after last_year", "too many countries"],
)
def test_invalid_queries_are_rejected_before_the_repository_is_asked(changes) -> None:
    repository = FakeRepository()

    with pytest.raises(InvalidQueryError):
        PeriodAverageService(repository).get_report(make_query(**changes))

    assert repository.average_calls == []


def test_an_unknown_indicator_is_reported() -> None:
    repository = FakeRepository(indicator=None)

    with pytest.raises(UnknownIndicatorError, match="unknown indicator"):
        PeriodAverageService(repository).get_report(make_query())


def test_the_report_carries_the_indicator() -> None:
    report = PeriodAverageService(FakeRepository()).get_report(make_query())

    assert report.indicator == INDICATOR


@pytest.mark.parametrize(
    ("stored", "averaged"),
    [
        ((Sex.BOTH,), Sex.BOTH),
        ((Sex.BOTH, Sex.MALE, Sex.FEMALE), Sex.BOTH),
        ((Sex.FEMALE,), Sex.FEMALE),  # IHME endometriosis: stored for females only
        ((Sex.MALE, Sex.FEMALE), Sex.BOTH),  # never mix two sexes into one average
    ],
)
def test_only_one_sex_is_averaged(stored, averaged) -> None:
    repository = FakeRepository(sexes=stored)

    PeriodAverageService(repository).get_report(make_query())

    assert [sex for _, sex in repository.average_calls] == [averaged]
