"""The period-averages endpoint: JSON shape, parameters and status codes."""
from __future__ import annotations

from decimal import Decimal

import pytest

from app.database import get_db
from app.dependencies import get_period_average_service
from app.domain import IndicatorInfo
from app.main import app
from app.services.period_average_service import (
    DEFAULT_FIRST_YEAR,
    DEFAULT_LAST_YEAR,
    DEFAULT_PERIOD_YEARS,
    CountrySeries,
    InvalidQueryError,
    Period,
    PeriodAverageReport,
    UnknownIndicatorError,
)

CODE = "SH.XPD.CHEX.GD.ZS"
URL = f"/api/indicators/{CODE}/period-averages"

REPORT = PeriodAverageReport(
    indicator=IndicatorInfo(CODE, "Current health expenditure", "% of GDP"),
    periods=(Period(2015, 2019, "2015\u20132019"), Period(2020, 2020, "2020")),
    series=(CountrySeries("ROU", "Romania", (Decimal("5.70"), None)),),
)


class FakeService:
    """Returns a prepared report (or raises a prepared error) and records the queries."""

    def __init__(self, report=REPORT, error: Exception | None = None) -> None:
        self.report = report
        self.error = error
        self.queries = []

    def get_report(self, query):
        self.queries.append(query)
        if self.error is not None:
            raise self.error
        return self.report


def _use(service: FakeService) -> FakeService:
    app.dependency_overrides[get_period_average_service] = lambda: service
    return service


def test_the_answer_has_the_documented_shape(client) -> None:
    _use(FakeService())

    response = client.get(URL)

    assert response.status_code == 200
    assert response.json() == {
        "indicator": {"code": CODE, "name": "Current health expenditure", "unit": "% of GDP"},
        "periods": [
            {"start": 2015, "end": 2019, "label": "2015\u20132019"},
            {"start": 2020, "end": 2020, "label": "2020"},
        ],
        "series": [
            {"country_iso3": "ROU", "country_name": "Romania", "averages": [5.7, None]},
        ],
    }


def test_averages_are_json_numbers_not_strings(client) -> None:
    _use(FakeService())

    averages = client.get(URL).json()["series"][0]["averages"]

    assert isinstance(averages[0], float)


def test_query_parameters_reach_the_service(client) -> None:
    service = _use(FakeService())

    client.get(
        URL,
        params=[
            ("country", "ROU"), ("country", "FRA"), ("country", "ROU"),
            ("first_year", "2000"), ("last_year", "2010"), ("period_years", "2"),
        ],
    )

    (query,) = service.queries
    assert query.indicator_code == CODE
    assert query.country_iso3s == ("ROU", "FRA")  # a repeated country is kept once
    assert (query.first_year, query.last_year, query.period_years) == (2000, 2010, 2)


def test_missing_parameters_take_their_defaults(client) -> None:
    service = _use(FakeService())

    client.get(URL)

    (query,) = service.queries
    assert query.country_iso3s == ()
    assert (query.first_year, query.last_year, query.period_years) == (
        DEFAULT_FIRST_YEAR, DEFAULT_LAST_YEAR, DEFAULT_PERIOD_YEARS,
    )


@pytest.mark.parametrize(
    "params", [{"period_years": 0}, {"first_year": "abc"}, {"last_year": "20x3"}]
)
def test_malformed_values_are_rejected_before_the_service_is_called(client, params) -> None:
    service = _use(FakeService())

    response = client.get(URL, params=params)

    assert response.status_code == 422
    assert service.queries == []


@pytest.mark.parametrize(
    ("error", "status_code"),
    [
        (UnknownIndicatorError("unknown indicator 'WHOSIS_000001'"), 404),
        (InvalidQueryError("first_year 2010 is after last_year 2009"), 422),
    ],
)
def test_service_errors_become_http_errors(client, error, status_code) -> None:
    _use(FakeService(error=error))

    response = client.get(URL)

    assert response.status_code == status_code
    assert response.json() == {"detail": str(error)}


def test_the_endpoint_is_in_the_openapi_description(client) -> None:
    paths = client.get("/api/openapi.json").json()["paths"]

    assert "get" in paths["/api/indicators/{indicator_code}/period-averages"]


# ---- one test through all the layers, on the seed data of conftest ----

@pytest.fixture
def full_stack(client, session, seeded):
    app.dependency_overrides[get_db] = lambda: session
    return client


def test_full_stack_averages(full_stack) -> None:
    response = full_stack.get(
        URL,
        params=[("country", "ROU"), ("country", "FRA"),
                ("first_year", "2015"), ("last_year", "2020"), ("period_years", "5")],
    )

    assert response.status_code == 200
    body = response.json()
    assert [p["label"] for p in body["periods"]] == ["2015\u20132019", "2020"]
    assert [(s["country_name"], s["averages"]) for s in body["series"]] == [
        ("France", [11.0, 12.2]),
        ("Romania", [5.7, 6.2]),
    ]


def test_full_stack_unknown_indicator_is_404(full_stack) -> None:
    response = full_stack.get("/api/indicators/NOPE/period-averages")

    assert response.status_code == 404
    assert response.json() == {"detail": "unknown indicator 'NOPE'"}


def test_full_stack_too_many_countries_is_422(full_stack) -> None:
    countries = [("country", f"C{i:02d}") for i in range(21)]

    response = full_stack.get(URL, params=countries)

    assert response.status_code == 422
