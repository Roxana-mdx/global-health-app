"""Service tests: a fake repository and countries built so that the answer is known."""
from __future__ import annotations

import pytest

from app.domain import CountryValue, IndicatorInfo, RelationshipQuery
from app.errors import InvalidQueryError, UnknownIndicatorError
from app.models import Sex
from app.services.analysis_service import MIN_COUNTRIES, AnalysisService

X, Y, Z = "X", "Y", "Z"
GDP = "NY.GDP.PCAP.CD"


class FakeRepository:
    """Gives prepared rows and records how it was called."""

    def __init__(self, rows, sexes=None) -> None:
        self.rows = list(rows)
        self.sexes = sexes or {}
        self.mean_calls: list[tuple[dict, int, int]] = []

    def find_indicators(self, codes):
        return {code: IndicatorInfo(code, f"name of {code}", None) for code in codes
                if code != "UNKNOWN"}

    def sexes_of_indicators(self, codes):
        return {code: self.sexes.get(code, (Sex.BOTH,)) for code in codes}

    def country_means(self, sex_of, first_year, last_year):
        self.mean_calls.append((dict(sex_of), first_year, last_year))
        return self.rows


def _rows(code: str, values, region: str = "R") -> list[CountryValue]:
    """One country (C0, C1, ...) per value; ``None`` leaves the country out."""
    return [
        CountryValue(f"C{i}", f"Country {i}", region, code, float(v))
        for i, v in enumerate(values)
        if v is not None
    ]


def _query(**changes) -> RelationshipQuery:
    values = dict(x_code=X, y_code=Y, first_year=2015, last_year=2019)
    return RelationshipQuery(**{**values, **changes})


def _service(rows, **kwargs) -> tuple[AnalysisService, FakeRepository]:
    repository = FakeRepository(rows, **kwargs)
    return AnalysisService(repository), repository


def test_a_clear_straight_relation() -> None:
    x = list(range(12))
    y = [2 * v + 1 + (v % 3 - 1) * 0.1 for v in x]
    service, _ = _service(_rows(X, x) + _rows(Y, y))

    result = service.relationship(_query())

    assert result.n == 12
    assert result.pearson.coefficient > 0.99 and result.pearson.p_value < 0.001
    assert result.spearman.coefficient == pytest.approx(1.0)
    assert result.slope.value == pytest.approx(2.0, abs=0.05)
    assert result.slope.ci_low < 2.0 < result.slope.ci_high
    assert result.intercept == pytest.approx(1.0, abs=0.2)
    assert result.controlled_slope is None
    assert len(result.points) == 12


def test_a_falling_relation_has_negative_signs() -> None:
    x = [float(v) for v in range(15)]
    y = [50 - 1.5 * v + (v % 4 - 1.5) * 0.2 for v in x]
    service, _ = _service(_rows(X, x) + _rows(Y, y))

    result = service.relationship(_query())

    assert result.pearson.coefficient < -0.99
    assert result.slope.value == pytest.approx(-1.5, abs=0.05)
    assert result.slope.ci_high < 0  # a clear effect: the interval excludes 0


def test_the_control_removes_a_confounded_slope() -> None:
    # y depends only on z; x also follows z.
    z = [float(i) for i in range(30)]
    x = [v + (i % 3) * 0.5 for i, v in enumerate(z)]
    y = [3 * v + ((i * 7) % 5) * 0.1 for i, v in enumerate(z)]
    service, _ = _service(_rows(X, x) + _rows(Y, y) + _rows(Z, z))

    result = service.relationship(_query(control_code=Z))

    assert result.slope.value > 2.5
    assert abs(result.controlled_slope.value) < 0.3
    assert result.controlled_slope.ci_low < 0 < result.controlled_slope.ci_high
    assert result.control.code == Z


def test_countries_without_all_the_values_are_left_out() -> None:
    x = list(range(14))
    y = [2 * v for v in x]
    y[3] = None
    x[5] = None
    service, _ = _service(_rows(X, x) + _rows(Y, y))

    result = service.relationship(_query())

    assert result.n == 12
    assert {p.country_iso3 for p in result.points}.isdisjoint({"C3", "C5"})


def test_gdp_enters_as_log10() -> None:
    gdp = [10.0 ** (2 + i / 3) for i in range(12)]  # log10: 2, 2.33, 2.67, ...
    y = [float(i) for i in range(12)]
    service, _ = _service(_rows(GDP, gdp) + _rows(Y, y))

    result = service.relationship(_query(x_code=GDP))

    assert result.log10_codes == (GDP,)
    x_of = {point.country_iso3: point.x for point in result.points}
    assert x_of["C0"] == pytest.approx(2.0)
    assert x_of["C3"] == pytest.approx(3.0)
    assert result.slope.value == pytest.approx(3.0)  # y grows 3 per log10 unit


def test_the_points_keep_the_country_and_its_region() -> None:
    x = list(range(12))
    service, _ = _service(_rows(X, x, region="Europe") + _rows(Y, x, region="Europe"))

    points = {p.country_iso3: p for p in service.relationship(_query()).points}
    point = points["C2"]

    assert (point.country_iso3, point.country_name, point.region) == (
        "C2", "Country 2", "Europe",
    )


def test_one_sex_per_indicator_and_the_years_reach_the_repository() -> None:
    x = list(range(12))
    service, repository = _service(
        _rows(X, x) + _rows(Y, x), sexes={Y: (Sex.FEMALE,)}
    )

    result = service.relationship(_query(first_year=2016, last_year=2018))

    assert repository.mean_calls == [({X: Sex.BOTH, Y: Sex.FEMALE}, 2016, 2018)]
    assert result.sexes == ((X, Sex.BOTH), (Y, Sex.FEMALE))
    assert (result.first_year, result.last_year) == (2016, 2018)


@pytest.mark.parametrize(
    "changes",
    [
        {"first_year": 2020, "last_year": 2019},
        {"y_code": X},
        {"control_code": X},
        {"control_code": Y},
    ],
)
def test_invalid_queries_are_rejected_before_the_repository_is_asked(changes) -> None:
    service, repository = _service([])

    with pytest.raises(InvalidQueryError):
        service.relationship(_query(**changes))

    assert repository.mean_calls == []


@pytest.mark.parametrize("field", ["x_code", "y_code", "control_code"])
def test_an_unknown_indicator_is_reported(field) -> None:
    service, _ = _service([])

    with pytest.raises(UnknownIndicatorError, match="UNKNOWN"):
        service.relationship(_query(**{field: "UNKNOWN"}))


def test_too_few_countries_are_rejected() -> None:
    x = list(range(MIN_COUNTRIES - 1))
    service, _ = _service(_rows(X, x) + _rows(Y, x))

    with pytest.raises(InvalidQueryError, match="at least"):
        service.relationship(_query())


def test_an_indicator_without_any_value_is_rejected() -> None:
    service, _ = _service(_rows(X, range(12)))  # no value for Y

    with pytest.raises(InvalidQueryError, match=Y):
        service.relationship(_query())


@pytest.mark.parametrize("flat", [X, Y])
def test_an_indicator_with_the_same_value_everywhere_is_rejected(flat) -> None:
    # A correlation with a constant is not defined (NaN), and NaN cannot travel as JSON.
    values = {X: list(range(12)), Y: list(range(12))}
    values[flat] = [5.0] * 12
    service, _ = _service(_rows(X, values[X]) + _rows(Y, values[Y]))

    with pytest.raises(InvalidQueryError, match=f"{flat} has the same value"):
        service.relationship(_query())
