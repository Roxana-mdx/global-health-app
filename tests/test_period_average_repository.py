"""The queries of the period-average repository, on real PostgreSQL (seed data of conftest)."""
from __future__ import annotations

import pytest

from app.domain import PeriodAverageQuery
from app.models import Sex
from app.repositories.period_average_repository import PeriodAverageRepository

HEALTH = "SH.XPD.CHEX.GD.ZS"
ENDO = "ENDO_PREV_ASR"


@pytest.fixture
def repository(session, seeded) -> PeriodAverageRepository:
    return PeriodAverageRepository(session)


def make_query(**changes) -> PeriodAverageQuery:
    values = dict(
        indicator_code=HEALTH,
        country_iso3s=("FRA", "ROU"),
        first_year=2015,
        last_year=2020,
        period_years=5,
    )
    return PeriodAverageQuery(**{**values, **changes})


def _summary(rows):
    return [(r.country_iso3, r.period_start, float(r.average), r.observation_count) for r in rows]


def test_each_year_goes_into_the_period_that_starts_at_or_before_it(repository) -> None:
    rows = repository.average_by_period(make_query(), sex=Sex.BOTH)

    # ROU 2019 belongs to the period that starts in 2015, ROU 2020 to the one of 2020.
    assert _summary(rows) == [
        ("FRA", 2015, 11.0, 1),
        ("FRA", 2020, 12.2, 1),
        ("ROU", 2015, 5.7, 1),
        ("ROU", 2020, 6.2, 1),
    ]


def test_values_of_the_same_period_are_averaged(repository) -> None:
    rows = repository.average_by_period(make_query(period_years=10), sex=Sex.BOTH)

    assert _summary(rows) == [("FRA", 2015, pytest.approx(11.6), 2), ("ROU", 2015, pytest.approx(5.95), 2)]


def test_only_the_chosen_countries_and_years_count(repository) -> None:
    rows = repository.average_by_period(
        make_query(country_iso3s=("ROU",), first_year=2020, last_year=2020), sex=Sex.BOTH
    )

    assert _summary(rows) == [("ROU", 2020, 6.2, 1)]


def test_only_the_chosen_sex_is_averaged(repository) -> None:
    query = make_query(indicator_code=ENDO, country_iso3s=("ROU",), first_year=2019, last_year=2019)

    female = repository.average_by_period(query, sex=Sex.FEMALE)
    male = repository.average_by_period(query, sex=Sex.MALE)

    assert _summary(female) == [("ROU", 2019, pytest.approx(474.67), 1)]
    assert _summary(male) == [("ROU", 2019, pytest.approx(1.5), 1)]


def test_a_country_without_values_has_no_rows(repository) -> None:
    rows = repository.average_by_period(make_query(country_iso3s=("BRA",)), sex=Sex.BOTH)

    assert rows == []


def test_find_indicator(repository) -> None:
    info = repository.find_indicator(HEALTH)

    assert (info.code, info.name, info.unit) == (
        HEALTH, "Current health expenditure (% of GDP)", "% of GDP",
    )
    assert repository.find_indicator("NOPE") is None


def test_sexes_of_an_indicator(repository) -> None:
    assert repository.sexes_of_indicator(HEALTH) == (Sex.BOTH,)
    assert repository.sexes_of_indicator(ENDO) == (Sex.FEMALE, Sex.MALE)
    assert repository.sexes_of_indicator("NOPE") == ()
