"""Repository tests on real PostgreSQL, with the seed data of conftest."""
from __future__ import annotations

import pytest

from app.models import Sex
from app.repositories.analysis_repository import AnalysisRepository

HEALTH = "SH.XPD.CHEX.GD.ZS"
ENDO = "ENDO_PREV_ASR"


@pytest.fixture
def repository(session, seeded) -> AnalysisRepository:
    return AnalysisRepository(session)


def _by_country(rows) -> dict[tuple[str, str], float]:
    return {(row.country_iso3, row.indicator_code): row.value for row in rows}


def test_the_mean_of_each_country_over_the_years(repository) -> None:
    rows = repository.country_means({HEALTH: Sex.BOTH}, 2015, 2020)

    assert _by_country(rows) == {
        ("FRA", HEALTH): pytest.approx(11.6),  # (11.0 + 12.2) / 2
        ("ROU", HEALTH): pytest.approx(5.95),  # (5.7 + 6.2) / 2
        ("KEN", HEALTH): pytest.approx(4.5),
    }


def test_only_the_years_in_the_range_count(repository) -> None:
    rows = repository.country_means({HEALTH: Sex.BOTH}, 2015, 2019)

    assert _by_country(rows)[("FRA", HEALTH)] == pytest.approx(11.0)  # 2020 is left out
    assert _by_country(rows)[("ROU", HEALTH)] == pytest.approx(5.7)


def test_each_indicator_uses_its_own_sex(repository) -> None:
    rows = repository.country_means({HEALTH: Sex.BOTH, ENDO: Sex.FEMALE}, 2015, 2019)

    values = _by_country(rows)
    assert values[("ROU", ENDO)] == pytest.approx(474.67)  # the male 1.5 is not mixed in
    assert values[("KEN", ENDO)] == pytest.approx(300.1)
    assert values[("BRA", ENDO)] == pytest.approx(420.8)


def test_another_sex_gives_the_rows_of_that_sex(repository) -> None:
    rows = repository.country_means({ENDO: Sex.MALE}, 2015, 2019)

    assert _by_country(rows) == {("ROU", ENDO): pytest.approx(1.5)}


def test_only_the_requested_indicators_are_returned(repository) -> None:
    rows = repository.country_means({ENDO: Sex.FEMALE}, 2015, 2019)

    assert {row.indicator_code for row in rows} == {ENDO}


def test_rows_carry_the_country_details_in_name_order(repository) -> None:
    rows = repository.country_means({ENDO: Sex.FEMALE}, 2015, 2019)

    assert [(r.country_name, r.region) for r in rows] == [
        ("Brazil", "Latin America & Caribbean"),
        ("Kenya", "Sub-Saharan Africa"),
        ("Romania", "Europe & Central Asia"),
    ]


def test_no_indicator_asked_gives_no_rows(repository) -> None:
    assert repository.country_means({}, 2015, 2019) == []


def test_only_known_indicators_are_found(repository) -> None:
    found = repository.find_indicators([HEALTH, "NOPE"])

    assert list(found) == [HEALTH]
    assert (found[HEALTH].name, found[HEALTH].unit) == (
        "Current health expenditure (% of GDP)", "% of GDP",
    )


def test_the_sexes_stored_for_each_indicator(repository) -> None:
    sexes = repository.sexes_of_indicators([HEALTH, ENDO, "NOPE"])

    assert sexes == {
        HEALTH: (Sex.BOTH,),
        ENDO: (Sex.FEMALE, Sex.MALE),
        "NOPE": (),
    }
